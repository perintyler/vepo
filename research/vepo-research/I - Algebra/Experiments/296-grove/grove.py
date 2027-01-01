"""Three-round profile compiler for a wide root with small branches."""
from functools import cache

from canopy import forest, size
from pooled import join, pareto


NEG = float('-inf')


def _best(rows):
    # Keep a coordinate skyline. Each coordinate is a price or a 0/1 surcharge.
    result = []
    for x in sorted(set(rows)):
        if not any(all(a <= b for a, b in zip(y, x)) for y in result):
            result.append(x)
    return tuple(result)


def _pair(e, a, f, b):
    return max(a + max(f, b), e + b)


def _attach(rows):
    for k, e, a in rows:
        yield (k, e+1, a)
        yield (k+1, k+1, 1 + max(e+1, a))


@cache
def two(tree):
    if tree is None:
        return ((0, 0, NEG),)
    if not tree:
        return ((0, 1, NEG),)
    rows = ((0, 0, NEG),)
    for child in tree:
        rows = _best((k+h, e+f, _pair(e, a, f, b))
                     for k, e, a in rows for h, f, b in two(child))
    return _best(_attach(rows))


@cache
def price(tree):
    w, e = min((max(e, a), e) for _, e, a in two(tree))
    return w, int(e == w)


@cache
def _partition(tree, cap):
    weight = 1
    cuts = 0
    blocks = []
    for child in tree:
        if child:
            c, u = _partition(child, cap)
            if u > cap:
                return 0, u
            cuts += c
            weight += u
            blocks.append(u)
        else:
            weight += 1
    for value in sorted(blocks, reverse=True):
        if weight <= cap:
            break
        weight -= value
        cuts += 1
    return cuts, weight


@cache
def _positive(tree):
    lower = sum(price(x)[0] for x in tree)
    internal = [x for x in tree if x]
    if (internal and len(tree)+1 <= lower and
            len(internal) + max(map(size, internal)) <= lower):
        return lower
    best = size(tree)
    for cap in range(1, size(tree)):
        cuts, weight = _partition(tree, cap)
        if weight <= cap:
            best = min(best, cuts+cap)
            if best <= lower:
                break
    return max(lower, best)


def _put(table, key, a):
    if key not in table or a < table[key]:
        table[key] = a


@cache
def options(tree):
    """Enumerate CANOPY first summaries only within a branch."""
    table = {(0, ()): NEG}
    for child in tree:
        next_row = {}
        for (k, row), a in table.items():
            w = sum(price(t)[0] for t in row)
            for h, z, b in options(child):
                merged = row if z is None else tuple(sorted((*row, z)))
                _put(next_row, (k+h, merged), _pair(w, a, price(z)[0], b))
        table = next_row
    if tree:
        for (k, row), a in list(table.items()):
            _put(table, (k+1, None), max(a, _positive(row)))
    return tuple((k, row, a) for (k, row), a in table.items())


def _local(tree):
    return min(k + max(price(z)[0], a) for k, z, a in options(tree))


def _choices(tree, bound):
    for k, z, a in options(tree):
        w, tight = price(z)
        if k + max(w, a) <= bound:
            for h, e, b in two(z):
                yield (k, w, tight, a, h, e, b)


def _merge(row, other, limit):
    for k, w, tight, a, h, e, b in row:
        for l, x, strict, c, j, f, d in other:
            active = _pair(w, a, x, c)
            if k+l + max(w+x, active) <= limit:
                yield k+l, w+x, tight * strict, active, h+j, e+f, _pair(e, b, f, d)


def _single_cut(tree):
    """Cut one internal node in a branch. Return surviving shape and positive price."""
    if tree:
        yield None, _positive(tree)
    for i, child in enumerate(tree):
        rest = tree[:i] + tree[i+1:]
        side = sum(price(x)[0] for x in rest)
        for z, active in _single_cut(child):
            yield (rest if z is None else tuple(sorted((*rest, z)))), side + active


def _root(tree, lower):
    direct = 1 + _positive(tree)
    yield direct, 1, 1, 1
    if direct == lower:
        return
    for i, child in enumerate(tree):
        rest = tree[:i] + tree[i+1:]
        side = sum(price(x)[0] for x in rest)
        for z, active in _single_cut(child):
            remaining = rest if z is None else tuple(sorted((*rest, z)))
            if 2 + max(_positive(remaining), side+active) == lower:
                yield lower, 2, 2, 2
                return
    if not any(tree):
        return
    if size(tree) < 25:
        for k, z, a in options(tree):
            if z is None:
                yield k+a, k, k, k
        return
    raise ValueError("uncertified first root cut")


def profile3(tree, stats=None):
    if not tree:
        return ((1, 1, 1, 1),)
    base = sum(map(_local, tree))
    result = list(_root(tree, base+1))
    limit = result[0][0] - 1
    row = ((0, 0, 1, NEG, 0, 0, NEG),)
    todo = base
    for child in tree:
        w = _local(child)
        todo -= w
        other = _best(_choices(child, w + limit-base))
        if stats is not None:
            stats.append((len(row), len(other), len(options(child))))
        row = _best(_merge(row, other, limit-todo))
    for k, w, tight, a, h, e, b in row:
        first = k + max(a, w+tight)
        for _, cost, active in _attach(((h, e, b),)):
            result.append((first, k+max(cost, active), k+cost, k+cost))
    return pareto(result)


def combined3(paths):
    result = ((0, 0, 0, 0),)
    for t in forest(paths):
        result = join(result, profile3(t))
    return result
