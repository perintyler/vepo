"""Threshold verification with uniform leave-one-out views. See QUOTA.md."""

from dataclasses import dataclass
from fractions import Fraction
from math import comb


@dataclass(frozen=True)
class Strategy:
    regret: Fraction
    switch_after: int | None
    switch_probability: Fraction
    ordinary_first: bool


def _mask(bits, full):
    if type(bits) is not int or not 0 <= bits <= full:
        raise ValueError("expected an input mask within the stated width")


def _full(width, quota):
    if type(width) is not int or not 2 <= width <= 4096:
        raise ValueError("expected width in 2..4096")
    if type(quota) is not int or not 1 <= quota <= width:
        raise ValueError("expected quota in 1..width")
    return (1 << width) - 1


def _balanced(m, k, r):
    # Require k to divide C(m+1, r-j+1) for j=1,...,k-1.
    first = max(0, r - k + 2)
    last = min(m + 1, r)
    count = comb(m + 1, first)
    for i in range(first, last + 1):
        if count % k:
            return False
        count = count * (m + 1 - i) // (i + 1)
    return True


def strategy(width, special, quota):
    """Reserve a uniform special bit. Possibly switch to an ordinary omission."""
    full = _full(width, quota)
    _mask(special, full)
    if special in (0, full):
        raise ValueError("need both special and ordinary checks")
    k = special.bit_count()
    m = width - k
    r = quota - 1
    count = comb(width - 1, r)
    tail = min(r, width - 1 - r)
    after = None
    probability = Fraction(0)
    gap = 0
    if k * tail <= m:
        after = 0 if tail == r else k - 1
        # The only possible excess is at the nearer end of the special layers.
        peak = comb(m, tail)
        gap = peak * (m + 1 - k * tail) // (m + 1 - tail)
        probability = Fraction(gap, (k + 1) * peak)
    regret = Fraction((k * k - 1) * count + gap,
                      k * (k + 1) * (1 << (width - 1)))
    return Strategy(regret, after, probability, not gap and _balanced(m, k, r))


def _rank(mask, active):
    """Rank active among equal-weight submasks in increasing integer order."""
    rank = seen = ones = 0
    count = 1
    while mask:
        bit = mask & -mask
        mask ^= bit
        # Invariant before each bit is count = C(seen, ones).
        if active & bit:
            skipped = count * (seen - ones) // (ones + 1)
            rank += skipped
            count += skipped
            ones += 1
        else:
            count = count * (seen + 1) // (seen + 1 - ones)
        seen += 1
    return rank


def balanced_omission(width, special, quota, ordinary_active):
    """After inspecting all ordinary bits, return one special bit mask to omit."""
    if not strategy(width, special, quota).ordinary_first:
        raise ValueError("ordinary-first balancing is not certified")
    ordinary = ((1 << width) - 1) ^ special
    _mask(ordinary_active, ordinary)
    if ordinary_active & special:
        raise ValueError("expected only ordinary outcomes")
    j = quota - 1 - ordinary_active.bit_count()
    k = special.bit_count()
    index = _rank(ordinary, ordinary_active) % k
    if j % 2:
        index = k - 1 - index
    for _ in range(index):
        special &= special - 1
    return special & -special


def resolve(width, quota, unseen, active):
    """Return a forced quota decision, or None when more checks are needed."""
    full = _full(width, quota)
    _mask(unseen, full)
    _mask(active, full)
    if active & unseen:
        raise ValueError("active includes unseen checks")
    hits = active.bit_count()
    if hits >= quota:
        return True
    if hits + unseen.bit_count() < quota:
        return False
    return None
