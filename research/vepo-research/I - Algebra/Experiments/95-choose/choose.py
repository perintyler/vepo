"""Minimum-cost exact disagreement probes on decomposable decision circuits."""

from collections import Counter
from heapq import merge
from math import gcd

from flat import _independent, _inspect
from orbit import alignments, partition


class Choices:
    """Builder for an acyclic family of partial assignments."""

    def __init__(self):
        self.nodes = []

    def _add(self, rule):
        self.nodes.append(rule)
        return len(self.nodes) - 1

    def leaf(self, scope, enabled=()):
        return self._add(('leaf', frozenset(scope), frozenset(enabled)))

    def either(self, *indices):
        if not indices:
            raise ValueError('union needs alternatives')
        return self._add(('or', *indices))

    def both(self, left, right):
        return self._add(('and', left, right))

    def weight(self, names, lo, hi):
        """Family with between lo and hi enabled names, inclusive."""
        names = tuple(names)
        if not 0 <= lo <= hi <= len(names) or len(set(names)) != len(names):
            raise ValueError('invalid cardinality')
        levels = [self.leaf(())]
        for i in names:
            off, on = self.leaf([i]), self.leaf([i], [i])
            new = []
            for k in range(min(len(levels), hi) + 1):
                alts = []
                if k < len(levels):
                    alts.append(self.both(levels[k], off))
                if k:
                    alts.append(self.both(levels[k - 1], on))
                new.append(self.either(*alts))
            levels = new
        return self.either(*levels[lo:])


def _pairs(a, b):
    def stream(x):
        for y in b:
            yield (x[0] + y[0], x[1] | y[1], x, y)

    for cost, key, x, y in merge(*(stream(x) for x in a), key=lambda p: p[:2]):
        yield cost, key, [u * v for u, v in zip(x[2], y[2])]


def _reduce(rows, width, work):
    pivots = {}
    kept = []
    for cost, key, row in rows:
        work['candidates'] += 1
        if _independent(row, pivots, None, work):
            kept.append((cost, key, row))
            if len(kept) == width:
                break
    return kept


def _first(p, q, probes, work):
    n, tests = alignments(p, q, (s for _, s in probes))
    classes = n
    known = []
    for entry in probes:
        edges = tests[entry[1]]
        if edges is None:
            yield entry
            return
        count = partition(n, known + list(edges), work=work).classes
        if count < classes:
            yield entry
            classes = count
            known.extend(edges)


def cheapest(first, second, choices, root, costs, *, exact_support=True,
             max_shift=8192, work=None):
    """Return sorted (cost, mask) probes. See CHOOSE.md for requirements.

    Costs map names to integer activation prices. Ties favor smaller mask
    integers with the first declared cost key as least significant bit.
    The circuit ending at root must mention exactly the cost keys.
    """
    if work is None:
        work = Counter()
    p, q = tuple(map(tuple, first)), tuple(map(tuple, second))
    names = {}
    columns = {}
    _inspect(p, names, columns)
    _inspect(q, names, columns)
    if not names.keys() <= costs.keys() or any(type(c) is not int for c in costs.values()):
        raise ValueError('missing decision or noninteger price')
    if type(root) is not int or not 0 <= root < len(choices.nodes):
        raise ValueError('invalid root')
    flags = {i: 1 << k for k, i in enumerate(costs)}
    unit = gcd(*(d for _, terms in columns for _, d in terms)) or 1
    if any(sum(abs(d) for _, d in terms) // unit > max_shift for _, terms in columns):
        raise OverflowError('shift budget')
    table = []
    width = 1 + len(columns)
    for rule in choices.nodes[:root + 1]:
        op, *args = rule
        if op == 'leaf':
            scope, on = args
            if not on <= scope <= costs.keys():
                raise ValueError('invalid leaf')
            row = [1]
            for name, terms in columns:
                active = name not in scope or name in on
                d = sum(abs(v) for j, v in terms
                        if j in scope and (j in on) == (v > 0))
                row.append(1 << (d // unit) if active else 0)
            rows = [(sum(costs[i] for i in on), sum(flags[i] for i in on), row)]
        else:
            if any(type(i) is not int or not 0 <= i < len(table) for i in args):
                raise ValueError('invalid or forward reference')
            scope, rows = table[args[0]]
            if op == 'or':
                if any(table[i][0] != scope for i in args):
                    raise ValueError('unequal scopes')
                rows = merge(*(table[i][1] for i in args), key=lambda r: r[:2])
            elif op == 'and':
                other, right = table[args[1]]
                if scope & other:
                    raise ValueError('overlapping scopes')
                scope = scope | other
                work['pairs'] += len(rows) * len(right)
                rows = _pairs(rows, right)
            else:
                raise ValueError('unknown operation')
            rows = _reduce(rows, width, work)
        table.append((scope, rows))
    scope, rows = table[root]
    if scope != costs.keys():
        raise ValueError('incomplete scope')
    work['rank'] += len(rows)
    work['nodes'] += len(table)
    probes = tuple((cost, frozenset(i for i in flags if key & flags[i]))
                   for cost, key, _ in rows)
    return tuple(_first(p, q, probes, work)) if exact_support else probes
