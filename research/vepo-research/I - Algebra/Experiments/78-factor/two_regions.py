"""Exact linked optimization for the concatenation of two independent choices."""

from collections import Counter

from sparse import SparsePair


def _common(x, y):
    i = 0
    while i < min(len(x), len(y)) and x[i] == y[i]:
        i += 1
    return x[:i]


def optimize_two(left, right, header=1, *, extra=0, token_cost=None,
                 max_matches=100_000, work=None):
    """Minimize storage plus menu charges, permitting arbitrary repeated tests.

    Inputs are (name, zero_word, one_word) with two different names.
    Each menu costs header plus extra when named. Stored token weights
    default to one. max_matches limits matching pairs per sparse index.
    The result preserves the word at each of the four assignments.
    """
    x, a0, a1 = left
    y, b0, b1 = right
    if x == y:
        raise ValueError('expected distinct names')
    a = tuple(a0), tuple(a1)
    b = tuple(b0), tuple(b1)
    if work is None:
        work = Counter()

    def index(u, v):
        return SparsePair(u, v, header=header, extra=extra,
                          token_cost=token_cost, max_matches=max_matches, work=work)

    if a[0] == a[1]:
        return index(a[0] + b[0], a[0] + b[1]).stages(y)
    if b[0] == b[1]:
        return index(a[0] + b[0], a[1] + b[0]).stages(x)
    suffix = _common(a[0][::-1], a[1][::-1])[::-1]
    prefix = _common(*b)
    # Shifting the boundary changes both cuts by exactly the same amount.
    l = index((a[0] + prefix)[::-1], (a[1] + prefix)[::-1])
    r = index(suffix + b[0], suffix + b[1])
    width = len(suffix) + len(prefix)
    work['cuts'] += width + 1
    optimum, cut = min((l.twice(width - j, width - j) + r.twice(j, j), j)
                       for j in range(width + 1))
    del l, r
    delta = cut - len(suffix)
    l = index(*((w + prefix)[:len(w) + delta] for w in a))
    r = index(*((suffix + w)[cut:] for w in b))
    assert l.twice() + r.twice() == optimum
    return l.stages(x) + r.stages(y)
