"""Robustly recover independent word choices from a fixed noisy oracle."""

from collections import Counter
from math import ceil, log

from once import _orient, _schedule, _window


def sample_bound(k, error, failure):
    """Sufficient number of independent uniform centers, by Hoeffding."""
    if (type(k) is not int or k < 0 or not 0 <= error < 1 / 8
            or not 0 < failure < 1):
        raise ValueError('require k >= 0, error below 1/8 and failure in (0, 1)')
    tests = k * (k + 1) // 2 + 1
    return 1 + ceil((log(4 * tests / 3) - log(failure)) / (8 * (1 / 8 - error)**2))


def _product(*words):
    stack = []
    for word in words:
        for x in word:
            if stack and stack[-1] == -x:
                stack.pop()
            else:
                stack.append(x)
    return tuple(stack)


def _inverse(word):
    return tuple(-t for t in reversed(word))


def _positive(order, ratios, base, tokens):
    # Recover positive words at a shortest baseline and its single flips.
    flips = {i for i in order if sum(1 if t > 0 else -1 for t in ratios[i]) < 0}

    def emit(on):
        word = _product(*(ratios[i] for i in order if i in on), base)
        if any(t < 0 for t in word):
            raise ValueError('negative letter in reconstructed word')
        return tuple(tokens[t - 1] for t in word)

    shortest = emit(flips)
    single = {i: emit(flips ^ {i}) for i in order}
    if any(len(w) < len(shortest) for w in single.values()):
        raise ValueError('inconsistent reconstructed lengths')
    windows = {i: _window(shortest, w) for i, w in single.items()}
    plan = _schedule(shortest, single, windows, order)
    if plan is None:
        raise ValueError('inconsistent reconstructed order')
    return _orient(plan, flips)


def recover_once(names, observe, centers, *, work=None):
    """Decode noisy words. Each center is a bit mask in the supplied order.

    For a sampling guarantee use sample_bound iid uniform masks or the
    entire cube once. Observe a frozenset of enabled names. The oracle
    must be fixed and differ from a read-once function on less than an
    eighth of the cube. Returns a linked plan. Failed decoding may raise
    ValueError or return a different plan outside the success event.
    """
    names = tuple(names)
    masks = tuple(centers)
    k = len(names)
    if len(set(names)) != k or not masks or any(
            type(s) is not int or s < 0 or s.bit_length() > k for s in masks):
        raise ValueError('expected unique names and nonempty valid sample')
    if work is None:
        work = Counter()
    # Repeated centers retain their multiplicity in each vote.
    counts = Counter(masks)
    m = len(masks)
    codes, seen = {}, {}

    def query(s):
        if s not in seen:
            on = frozenset(n for i, n in enumerate(names) if s >> i & 1)
            seen[s] = tuple(codes.setdefault(t, len(codes) + 1) for t in observe(on))
            work['queries'] += 1
            work['tokens'] += len(seen[s])
        return seen[s]

    edges = {}
    for s in counts:
        query(s)
        for i in range(k):
            bit = 1 << i
            low = s & ~bit
            if (low, i) not in edges:
                edges[low, i] = _product(query(low | bit), _inverse(query(low)))

    prefix = {s: () for s in counts}
    order, ratios = [], {}
    remaining = list(range(k))
    while remaining:
        for i in remaining:
            bit = 1 << i
            votes = Counter()
            for s, weight in counts.items():
                p = prefix[s]
                ratio = _product(_inverse(p), edges[s & ~bit, i], p)
                votes[ratio] += weight
            work['votes'] += len(counts)
            winner, n = votes.most_common(1)[0]
            if 4 * n > 3 * m:
                break
        else:
            raise ValueError('no reliable next decision')
        remaining.remove(i)
        if winner:
            order.append(names[i])
            ratios[names[i]] = winner
            for s in counts:
                if s & bit:
                    prefix[s] = _product(prefix[s], winner)

    bases = Counter()
    for s, weight in counts.items():
        bases[_product(_inverse(prefix[s]), query(s))] += weight
    base, n = bases.most_common(1)[0]
    if 2 * n <= m:
        raise ValueError('no reliable baseline')
    return _positive(order, ratios, base, tuple(codes))
