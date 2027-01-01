"""Exact fixed-round vacancy profiles for small trie shapes."""
from functools import cache

from pooled import join, pareto
from thicket import shape

_NEVER = float('-inf')


def forest(paths):
    def strip(row):
        return tuple(sorted(strip(kids) for _, kids in row))
    return strip(shape(paths))


@cache
def size(tree):
    return 1 + sum(map(size, tree))


def _remember(table, key, value):
    table[key] = min(table.get(key, float('inf')), value)


@cache
def _blocks(tree, r):
    """First partitions. Price closed blocks at r remaining rounds."""
    table = {(0, ()): 0}
    for child in tree:
        combined = {}
        for (k, row), peak in table.items():
            for h, top, other in _blocks(child, r):
                _remember(combined, (k+h, tuple(sorted((*row, top)))), max(peak, other))
                if child:
                    _remember(combined, (k+h+1, row), max(peak, other, single(top, r)))
        table = combined
    return tuple((k, row, peak) for (k, row), peak in table.items())


@cache
def single(tree, r):
    """Exactly one file under the root, which carries an exact-leaf obligation."""
    if r == 1:
        return size(tree)
    return min(k + max(peak, single(top, r-1))
               for k, top, peak in _blocks(tree, r-1))


@cache
def worst(tree, r):
    return min(map(max, profile(tree, r)))


@cache
def _options(tree, r):
    """k probes, shape on zero, maximum residual on positive, r rounds left."""
    table = {(0, ()): _NEVER}
    for child in tree:
        combined = {}
        for (k, row), active in table.items():
            left = sum(worst(x, r) for x in row)
            for h, top, positive in _options(child, r):
                right = 0 if top is None else worst(top, r)
                merged = row if top is None else tuple(sorted((*row, top)))
                score = max(active + max(positive, right), left + positive)
                _remember(combined, (k+h, merged), score)
        table = combined
    if tree:
        for (k, row), active in list(table.items()):
            cost = max(active, single(row, r), sum(worst(x, r) for x in row))
            _remember(table, (k+1, None), cost)
    return tuple((k, row, active) for (k, row), active in table.items())


@cache
def profile(tree, rounds):
    """One nonempty top-level component. () is a single node."""
    if type(rounds) is not int or rounds < 1:
        raise ValueError("need positive rounds")
    if rounds == 1:
        return ((size(tree),)*2,)
    points = []
    for k, zero, active in _options(tree, rounds-1):
        tail = ((0,)*rounds,) if zero is None else profile(zero, rounds-1)
        price = k + max(active, min(map(max, tail)))
        for row in tail:
            points.append((price, *(k+x for x in row)))
    return pareto(points)


def combined(paths, rounds):
    if type(rounds) is not int or rounds < 1:
        raise ValueError("need positive rounds")
    result = ((0,)*(rounds+1),)
    for tree in forest(paths):
        result = join(result, profile(tree, rounds))
    return result
