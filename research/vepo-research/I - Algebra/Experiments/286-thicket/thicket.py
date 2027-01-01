"""Exact worst probes for joint vacancy. Sized for small trie components."""
from functools import cache

from guards import _valid

_POINT = (True, ())


def shape(names):
    """Serialize an antichain of byte paths as an unordered forest."""
    root = {}
    for p in set(names):
        _valid(p)
        node = root
        for component in p.split(b'/'):
            if None in node:
                raise ValueError("comparable names")
            node = node.setdefault(component, {})
        if node:
            raise ValueError("comparable names")
        node[None] = True

    def build(tree):
        return tuple(sorted((True, build(ch)) for k, ch in tree.items() if k is not None))

    return build(root)


def _join(rest, active, children):
    if not active and not children:
        return rest
    return tuple(sorted((*rest, (active, children))))


@cache
def size(forest):
    return sum(1 + size(ch) for _, ch in forest)


@cache
def _probes(forest):
    """Zero, missing leaf, residual outside, active, children, Boolean outside."""
    out = set()
    for i, (active, children) in enumerate(forest):
        rest = forest[:i] + forest[i+1:]
        absent = _join(rest, False, children) if active else None
        out.add((rest, absent, rest, active, children, rest))
        for zero, miss, outside, flag, below, other in _probes(children):
            out.add((_join(rest, active, zero),
                     _join(rest, active, miss) if miss is not None else None,
                     _join(rest, False, outside), flag, below, tuple(sorted(rest + other))))
    return tuple(out)


def numeric(forest, limit=None):
    """Minimax with exact subtree counts and an optional upper bound on files."""
    if limit is not None and (type(limit) is not int or limit < 0):
        raise ValueError("bad file limit")
    if not forest or limit == 0:
        return 0
    if limit is not None and limit >= 2 * size(forest):
        limit = None
    if limit is None and len(forest) > 1:
        return sum(numeric((t,)) for t in forest)
    return _solve(forest, limit)


@cache
def _solve(forest, limit):
    best = size(forest)
    for zero, miss, outside, active, below, _ in _probes(forest):
        if miss is not None:
            best = min(best, 1 + numeric(miss, limit))
        if not below:
            continue
        cost = 1 + numeric(zero, limit)
        if cost >= best:
            continue
        bound = 2 * (1 + size(below))
        if limit is not None:
            bound = min(bound, limit)
        for m in range(1, bound + 1):
            residual = None if limit is None else limit - m
            inside = tuple(sorted(below + (_POINT,))) if active and m == 1 else below
            cost = max(cost, 1 + numeric(outside, residual) + numeric(inside, m))
            if cost >= best:
                break
        best = min(best, cost)
    return best


def boolean(forest):
    """Minimax when a subtree probe reveals only emptiness."""
    return sum(_binary(tree) for tree in forest)


@cache
def _binary(tree):
    best = size((tree,))
    for zero, miss, _, active, below, other in _probes((tree,)):
        if miss is not None:
            best = min(best, 1 + boolean(miss))
        if below and (active, below) != tree:
            cost = max(boolean(zero), boolean(other) + _binary((active, below)))
            best = min(best, 1 + cost)
    return best


def fork(index, stem, short, long):
    """Four probes for a four-component stem with a short and a long arm."""
    for p in (stem, short, long):
        _valid(p)
    arm = long.split(b'/')[0]
    if stem.count(b'/') != 3 or b'/' in short or long.count(b'/') != 1 or arm == short:
        raise ValueError("expected fork shape")
    a, b, c, _ = stem.split(b'/')
    left, middle, right = (stem + b'/' + p for p in (short, arm, long))
    index.work['shape'] += 1
    count = index.counts[stem]
    if not count:
        return all(index.leaf(p) is None for p in (a, a+b'/'+b, a+b'/'+b+b'/'+c))
    if count == 1:
        if index.check(index.counts[middle] > 0):
            return index.leaf(middle) is None and index.check(index.counts[right] == 0)
        return index.leaf(stem) is None and index.check(index.counts[left] == 0)
    return (index.check(index.counts[left] == 0) and index.leaf(middle) is None
            and index.check(index.counts[right] == 0))
