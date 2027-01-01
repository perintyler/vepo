"""Estimate a two-batch allocation from independent panels of paired checks."""

from dataclasses import dataclass
from fractions import Fraction
from math import comb, isqrt


@dataclass(frozen=True)
class Band:
    early: int
    lower: Fraction
    upper: Fraction


@dataclass(frozen=True)
class Allocation:
    chains: int
    early: int
    risk_bits: int
    regret: Fraction
    bands: tuple[Band, ...]


def _basis(t, d):
    # Count-indexed Bernstein scores for T_j(1 - 2u), degree raised to t.
    for j in range(d+1):
        weights = [(-1)**a * comb(2*j, 2*a) for a in range(j+1)]
        yield tuple(Fraction(sum(weights[a] * comb(t-j, i-a)
                                 for a in range(min(i, j)+1)), comb(t, i))
                    for i in range(t+1))


def _scores(t, k, basis):
    if k <= t:
        # Fraction of k-element subpanels with no hits.
        return tuple(Fraction(comb(t-i, k), comb(t, k)) for i in range(t+1)), Fraction(0)
    denominator = 4**k
    weights = [comb(2*k, k-j) * (2 if j else 1) for j in range(len(basis))]
    tail = 1 - Fraction(sum(weights), denominator)
    scores = tuple(sum(w*v for w, v in zip(weights, col)) / denominator
                   for col in zip(*basis))
    return scores, tail


def _clip(x):
    return max(Fraction(0), min(Fraction(1), x))


def plan(chains, histogram, *, degree, stride=1, risk_bits=8, max_work):
    """Bound expected excess reads per chain. See PORTFOLIO_FIT.md for assumptions."""
    if (type(histogram) is not tuple or len(histogram) < 2
            or any(type(v) is not int or v < 0 for v in histogram)
            or not sum(histogram)):
        raise ValueError("expected a positive number of equal-width panels")
    t = len(histogram) - 1
    if (type(degree) is not int or not 0 <= degree <= t
            or any(type(v) is not int or v < 1
                   for v in (chains, stride, risk_bits, max_work))):
        raise ValueError("invalid degree or positive integer setting")
    count = 1 + (chains+stride-1)//stride
    work = ((t+1)*(degree+1)**2
            + count*((t+1)*(degree+1) + chains+1))
    if work > max_work:
        raise ValueError("score work exceeds allowance")
    basis = tuple(_basis(t, degree)) if chains > t else ()
    panels = sum(histogram)
    bits = risk_bits + (2*count).bit_length()
    # Round sqrt(panels * bits / 2) upward without floating point.
    radius = Fraction(1 + isqrt((panels*bits-1)//2), panels)
    bands = []
    floor = None
    previous = -1
    for index in range(count):
        k = min(index*stride, chains)
        scores, bias = _scores(t, k, basis)
        mean = sum(v*w for v, w in zip(scores, histogram)) / panels
        error = bias + radius * (max(scores) - min(scores))
        lo = _clip(mean-error)
        hi = _clip(mean+error)
        bands.append(Band(k, Fraction(k, chains)+5*lo, Fraction(k, chains)+5*hi))
        # For actions rounding up to k, the miss probability is at least
        # that at k. The cheapest possible first term is (previous+1)/chains.
        bound = Fraction(previous+1, chains) + 5*lo
        floor = bound if floor is None else min(floor, bound)
        previous = k
    chosen = min(bands, key=lambda row: (row.upper, row.early))
    return Allocation(chains, chosen.early, risk_bits, chosen.upper-floor, tuple(bands))
