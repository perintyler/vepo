"""Plan uniform subsets from finite panels and inspect eight-position chains."""

from dataclasses import dataclass
from fractions import Fraction
from math import comb, isqrt

from chain_learner import Log, Opening, _required, verify
from portfolio_fit import Allocation, Band


def _chebyshev(d, x):
    a, b = Fraction(1), x
    for _ in range(d):
        a, b = b, 2*x*b-a
    return a


def _finite_score(k, t, d):
    # Normalize for equal error at zero and the oscillation extrema.
    error = 1 / (1 + _chebyshev(d, Fraction(k+1, k-1)))
    values = [error * _chebyshev(d, Fraction(k+1-2*j, k-1)) for j in range(d+1)]
    # Newton coefficients of the target polynomial in the binomial basis.
    # E[comb(X,r) | j] = comb(j,r) * comb(t,r) / comb(k,r).
    weights = []
    for r in range(d+1):
        weights.append(values[0] * comb(k, r) / comb(t, r))
        values = [b-a for a, b in zip(values, values[1:])]
    scores = tuple(sum(w*comb(i, r) for r, w in enumerate(weights)) for i in range(t+1))
    return scores, error


def _choose(k, t, degree, radius):
    if k <= t:
        scores = tuple(Fraction(comb(t-i, k), comb(t, k)) for i in range(t+1))
        return scores, radius * (max(scores)-min(scores))
    best = None
    for d in range(degree+1):
        scores, error = _finite_score(k, t, d)
        width = error + radius * (max(scores)-min(scores))
        if best is None or width < best[1]:
            best = scores, width
    return best


def plan(chains, histogram, *, degree, stride=1, risk_bits=8, max_work):
    """Estimate cost for a uniformly chosen early subset. See TEAM_INSPECTION.md."""
    if (type(histogram) is not tuple or len(histogram) < 2
            or any(type(x) is not int or x < 0 for x in histogram)
            or not sum(histogram)):
        raise ValueError("expected counts from one or more panels")
    t = len(histogram)-1
    if (any(type(v) is not int or v < 1 for v in (chains, stride, risk_bits, max_work))
            or chains < t or type(degree) is not int or not 0 <= degree <= t):
        raise ValueError("invalid population, grid, degree or budget")
    count = 1 + (chains+stride-1)//stride
    if count * (t+1) * (degree+1)**2 > max_work:
        raise ValueError("score work exceeds allowance")

    samples = sum(histogram)
    bits = risk_bits + (2*count).bit_length()
    radius = Fraction(1 + isqrt((samples*bits-1)//2), samples)
    bands = []
    previous = -1
    lower = None
    for index in range(count):
        k = min(index*stride, chains)
        scores, width = _choose(k, t, degree, radius)
        mean = sum(v*w for v, w in zip(scores, histogram)) / samples
        lo = max(Fraction(0), min(Fraction(1), mean-width))
        hi = max(Fraction(0), min(Fraction(1), mean+width))
        bands.append(Band(k, Fraction(k, chains)+5*lo, Fraction(k, chains)+5*hi))
        bound = Fraction(previous+1, chains) + 5*lo
        lower = bound if lower is None else min(lower, bound)
        previous = k
    chosen = min(bands, key=lambda row: (row.upper, row.early))
    return Allocation(chains, chosen.early, risk_bits, chosen.upper-lower, tuple(bands))


@dataclass(frozen=True)
class Receipt:
    reads: int
    batches: int
    witness: tuple[int, int, int] | None
    cuts: tuple[int, ...] | None


def inspect(chains, early, probe, *, budget):
    """Probe (chain, side, position) triples. Any distinct early IDs are safe."""
    if (type(chains) is not int or chains < 1 or type(early) is not tuple
            or any(type(i) is not int or not 0 <= i < chains for i in early)
            or len(set(early)) != len(early)):
        raise ValueError("expected distinct in-range chain IDs")
    if type(budget) is not int or budget < 11*chains:
        raise ValueError("insufficient read budget")

    selected = set(early)
    plans = [Opening(8, 208, 7) if h in selected else Opening(8, 224, 3)
             for h in range(chains)]
    seen = [(0, 0)] * chains
    marks = [[0, 0] for _ in plans]
    reads = 0
    for wave in (1, 2):
        request = ([(f.a, f.b) for f in plans] if wave == 1 else
                   [_required(f, m) for f, m in zip(plans, marks)])
        batch = tuple((h, s, i) for h in range(chains)
                      for s, mask, old in zip("AB", request[h], seen[h])
                      for i in range(8) if (mask & ~old) >> i & 1)
        reads += len(batch)
        if not batch or reads > 11*chains:
            raise RuntimeError("invalid batch or read overrun")
        answer = probe(batch)
        if (type(answer) is not tuple or len(answer) != len(batch)
                or any(type(v) is not bool for v in answer)):
            raise ValueError("one boolean per site in order required")
        for (h, s, i), value in zip(batch, answer):
            if value:
                marks[h][s == "B"] |= 1 << i
        seen = request
        for h, (a, b) in enumerate(marks):
            if b and a.bit_length() >= (b & -b).bit_length():
                return Receipt(reads, wave, (h, a.bit_length()-1, (b & -b).bit_length()-1), None)
    cuts = []
    for f, row, bits in zip(plans, seen, marks):
        cut, _ = verify(Log(f, row, tuple(bits)))
        if cut is None:
            raise RuntimeError("missing equality cover")
        cuts.append(cut)
    return Receipt(reads, 2, None, tuple(cuts))
