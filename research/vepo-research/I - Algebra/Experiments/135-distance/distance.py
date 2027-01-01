"""Pairwise hidden costs separating team discovery from membership learning."""

from collections import Counter
from dataclasses import dataclass
from itertools import combinations
from math import comb


def _multiply(left, right):
    terms = Counter()
    for (a, b), x in left.items():
        for (c, d), y in right.items():
            terms[a | c, b | d] += x*y
    return {m: c for m, c in terms.items() if c}


@dataclass(frozen=True)
class Model:
    width: int
    features: tuple
    constant: int
    terms: tuple

    def encode(self, a, b):
        return tuple(int(x & mask == mask) for x in (a, b) for mask in self.features)

    def value(self, profile):
        return self.constant + sum(w for i, j, w in self.terms if profile[i] and profile[j])


def instance(width, gap, target=None):
    """Binary objective. Diagonal entries encode unary prices.

    Correct encodings pay (D-gap)^2, times distance to (target,target)
    if supplied. D is Hamming distance between the two encoded words.
    Invalid auxiliary encodings pay strictly positive cost.
    """
    if type(width) is not int or type(gap) is not int or not 0 < gap <= width:
        raise ValueError("invalid dimensions")
    features = tuple(sum(1 << i for i in part)
                     for d in (1, 2, 3) for part in combinations(range(width), d))
    index = {mask: i for i, mask in enumerate(features)}
    half = len(features)
    bits = [1 << i for i in range(width)]
    delta = {(0, 0): -gap}
    for t in bits:
        delta[t, 0] = delta[0, t] = 1
        delta[t, t] = -2
    poly = _multiply(delta, delta)
    if target is not None:
        if type(target) is not int or not 0 <= target < 1 << width:
            raise ValueError("invalid target")
        distance = {(0, 0): 2*target.bit_count()}
        for t in bits:
            distance[t, 0] = distance[0, t] = -1 if target & t else 1
        poly = _multiply(poly, distance)
    penalty = 1+sum(map(abs, poly.values()))
    constant = poly.pop((0, 0), 0)
    terms = Counter()
    for (a, b), w in poly.items():
        i = index[a] if a else half+index[b]
        j = half+index[b] if b else i
        terms[i, j] += w
    for base in (0, half):
        for mask in features[width:]:
            bit = mask & -mask
            i, j = sorted((index[bit]+base, index[mask-bit]+base))
            k = index[mask]+base
            terms[i, j] += penalty
            terms[i, k] -= 2*penalty
            terms[j, k] -= 2*penalty
            terms[k, k] += 3*penalty
    return Model(width, features, constant,
                 tuple((i, j, w) for (i, j), w in terms.items() if w))


def bound(p):
    """Number of alternatives and a per-query bound. Requires p prime."""
    if type(p) is not int or p < 2 or any(p % i == 0 for i in range(2, p)):
        raise ValueError("expected a prime")
    m = 4*p-2
    return comb(m, 2*p-1), sum(comb(m, k) for k in range(p))
