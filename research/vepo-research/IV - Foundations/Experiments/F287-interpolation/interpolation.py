"""Interpolate known prefixes under a common window bound. See INTERPOLATION.md."""

from dataclasses import dataclass
from heapq import heapify, heappop, heappush


Counts = tuple[int, ...]


@dataclass(frozen=True)
class Interpolation:
    word: tuple[int, ...] | None
    conflict: tuple[Counts, Counts] | None


def _compatible(left, right, span):
    full, extra = divmod(sum(right) - sum(left), span)
    delta = [y - x for x, y in zip(left, right)]
    return min(delta) >= full and delta.count(full) <= span - extra


def _schedule(cuts, span):
    m = len(cuts[0])
    n = sum(cuts[-1])
    offsets = []
    bias = [-span * n] * m
    for p in reversed(cuts[1:]):
        t = sum(p)
        # After k visits the next one cannot precede 1 + span*k + bias.
        bias = [max(old, t - span * x) for old, x in zip(bias, p)]
        offsets.append(bias)

    counts = [0] * m
    last = [0] * m
    word = []
    for target, bias in zip(cuts[1:], reversed(offsets)):
        if any(x > y for x, y in zip(counts, target)):
            return None

        def release(i):
            return 1 + span * counts[i] + bias[i]

        # Each admission consumes one distinct position in this block's quota.
        pending = [(release(i), i) for i in range(m) if counts[i] < target[i]]
        heapify(pending)
        ready = []
        for rank in range(len(word) + 1, sum(target) + 1):
            while pending and pending[0][0] <= rank:
                _, i = heappop(pending)
                heappush(ready, (last[i], i))
            if not ready:
                return None
            previous, i = heappop(ready)
            if rank - previous > span:
                return None
            word.append(i)
            counts[i] += 1
            last[i] = rank
            if counts[i] < target[i]:
                heappush(pending, (release(i), i))

    if min(last) <= n - span:
        return None
    return tuple(word)


def interpolate(lengths, span, observations=()):
    """Return zero-based chain indices or a conflicting pair of count vectors.

    Each observation gives the count on each chain at a known passing prefix.
    Its rank is the sum of the counts. Both endpoints are implicit.
    """
    if (type(lengths) is not tuple or not 1 <= len(lengths) <= 100000
            or any(type(x) is not int or not 1 <= x <= 100000 for x in lengths)):
        raise ValueError("expected a tuple of positive chain lengths")
    n = sum(lengths)
    m = len(lengths)
    if n > 100000 or type(span) is not int or span < m:
        raise ValueError("at most 100000 actions and span at least the chain count")
    if type(observations) is not tuple or (len(observations) + 2) * m > 500000:
        raise ValueError("expected a tuple with at most 500000 counts including endpoints")
    span = min(n, span)
    zero = (0,) * m
    at = [None] * (n + 1)
    at[0], at[n] = zero, lengths
    duplicate = None
    for p in observations:
        if (type(p) is not tuple or len(p) != m
                or any(type(x) is not int or not 0 <= x <= y for x, y in zip(p, lengths))):
            raise ValueError("invalid prefix counts")
        t = sum(p)
        if at[t] is not None and at[t] != p:
            duplicate = (at[t], p)
        at[t] = p
    if duplicate is not None:
        return Interpolation(None, duplicate)
    cuts = [p for p in at if p is not None]
    if not _compatible(zero, lengths, span):
        return Interpolation(None, (zero, lengths))
    word = _schedule(cuts, span)
    if word is not None:
        return Interpolation(word, None)

    # The endpoints alone pass. Find the first additional cut that breaks
    # feasibility. The pairwise interpolation theorem puts it in a conflict.
    lo, hi = 0, len(cuts) - 2
    while hi - lo > 1:
        mid = (lo + hi) // 2
        if _schedule(cuts[:mid + 1] + [lengths], span) is None:
            hi = mid
        else:
            lo = mid
    bad = cuts[hi]
    for left in cuts[:hi]:
        if not _compatible(left, bad, span):
            return Interpolation(None, (left, bad))
    if not _compatible(bad, lengths, span):
        return Interpolation(None, (bad, lengths))
    raise RuntimeError("scheduler rejected without a pairwise conflict")
