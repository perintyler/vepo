"""Compare spectral filters for two or more sampled sign-grid positions."""

from collections import Counter
from dataclasses import dataclass
from fractions import Fraction as F
from math import comb, isqrt
from secrets import randbelow


@dataclass(frozen=True, slots=True)
class Filter:
    kind: str
    kernel: tuple[F, ...]   # indexed by Hamming distance
    bias: F
    norm: F
    pair_second: F

    @property
    def draws(self) -> int:
        x = self.pair_second
        return 2 + isqrt((x.numerator - 1) // x.denominator)

    def second_bound(self, draws: int) -> F:
        """Second moment bound on the complete randomized task score."""
        if type(draws) is not int or draws < 2:
            raise ValueError("need at least two draws")
        return self.norm**2 * (1 + F(4, draws)) + self.pair_second / comb(draws, 2)

    def score(self, positions, labels) -> F:
        """Replay all draw pairs including coincident indices."""
        d = len(self.kernel) - 1
        if (type(positions) is not tuple or len(positions) < 2
                or any(type(i) is not int or not 0 <= i < 8**d for i in positions)):
            raise ValueError("invalid position list")
        counts = Counter(positions)
        if (type(labels) is not dict or labels.keys() != counts.keys()
                or any(type(i) is not int or type(y) is not bool for i, y in labels.items())):
            raise ValueError("one named Boolean per distinct index required")
        pairs = [0] * (d + 1)
        seen = []
        for i, count in counts.items():
            pairs[0] += comb(count, 2)
            for j in seen:
                diff = i ^ j
                h = 0
                while diff:
                    h += int(bool(diff & 7))
                    diff >>= 3
                pairs[h] += count * counts[j] * (1 if labels[i] == labels[j] else -1)
            seen.append(i)
        return sum(x*y for x, y in zip(pairs, self.kernel)) / comb(len(positions), 2)

    def sample(self, inspect, *, cap, draw=randbelow):
        """Draw only if the planned count fits. Return positions, labels, score."""
        size = 8**(len(self.kernel) - 1)
        if type(cap) is not int or self.draws > cap:
            raise ValueError("insufficient draw budget")
        positions = tuple(draw(size) for _ in range(self.draws))
        if any(type(i) is not int or not 0 <= i < size for i in positions):
            raise ValueError("invalid ticket")
        labels = inspect(tuple(dict.fromkeys(positions)))
        return positions, labels, self.score(positions, labels)


def _weights(d, kind):
    if kind == "full":
        return [F(1)] * (d + 1)
    if kind == "window":
        k = d
        mass = 2**d
        while 2*mass < 3**d:
            k -= 1
            mass += comb(d, k)*2**k
        return [F(0)] * k + [F(1)] * (d + 1 - k)
    if kind != "signed":
        raise ValueError("unknown filter")
    # Polynomial in z with coefficients binom(d,k) u_k 2^k.
    # Common scaling cancels. Apply the six-axis polynomial, then full axes.
    a = [1]
    for block in ([(0, 0, -8, 33, 150, 33, -8)] * (d // 6)
                  + [(1, 2)] * (d % 6)):
        b = [0] * (len(a) + len(block) - 1)
        for j, x in enumerate(a):
            for k, y in enumerate(block):
                b[j+k] += x*y
        a = b
    return [F(x, comb(d, k)*2**k) for k, x in enumerate(a)]


def design(axes: int, kind: str) -> Filter:
    """Evaluate finite bias and sampling costs without enumerating the grid."""
    if type(axes) is not int or axes < 1:
        raise ValueError("need a positive dimension")
    d = axes
    u = _weights(d, kind)
    eig = [sum(comb(j, k)*2**k*u[k] for k in range(j+1)) for j in range(d+1)]
    scale = eig[-1]
    # Coefficients of (z-3)^(d-h) (1+z)^h from h=0 to d.
    row = [comb(d, k)*(-3)**(d-k) for k in range(d+1)]
    levels = []
    for h in range(d+1):
        levels.append(2**d * sum(x*y for x, y in zip(row, u)) / scale)
        if h < d:
            quotient = [0] * (d+1)
            for k in reversed(range(d)):
                quotient[k] = row[k+1] + 3*quotient[k+1]
            row = [quotient[k] + quotient[k-1] for k in range(d+1)]
    energy = sum(comb(d, h)*7**h*v*v for h, v in enumerate(levels)) / 8**d
    spectral = sum(comb(d, j)*7**(d-j)*v*v for j, v in enumerate(eig)) / scale**2
    if energy != spectral:
        raise ArithmeticError("kernel and spectral energies disagree")
    return Filter(kind, tuple(levels), max(map(abs, u))/scale,
                  max(map(abs, eig))/scale, energy)
