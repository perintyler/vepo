"""Verify a three-batch schedule and run it on a trusted immutable index."""
from dataclasses import dataclass
from functools import lru_cache

from guards import _valid, prefixes
from triwave import Tail, ordinary, singleton

_NEG = float('-inf')


def _layout(nodes):
    roots = []
    children = {p: [] for p in nodes}
    for q in sorted(nodes):
        p = q.rpartition(b'/')[0]
        (children[p] if p in nodes else roots).append(q)
    return roots, children


@lru_cache(maxsize=4096)
def _ordinary(nodes):
    return ordinary(nodes)


@lru_cache(maxsize=1024)
def _one(nodes):
    return singleton(nodes) if len(nodes) > 1 else _ordinary(nodes)


def _price(nodes, cuts, last):
    """All-zero survivors and largest residual over patterns with a positive cut."""
    roots, children = _layout(nodes)

    def cost(row):
        return len(row) if last else _ordinary(row).worst

    def fold(keys):
        zero = frozenset()
        empty = 0
        active = _NEG
        for p in keys:
            keep, positive = fold(children[p])
            if p in cuts:
                subtree = keep | {p}
                upper = len(subtree) if last else max(_one(subtree).worst, cost(keep))
                positive = max(positive, upper)
                keep = frozenset()
            else:
                keep = keep | {p}
            w = cost(keep)
            active = max(active + max(w, positive), empty + positive)
            zero = zero | keep
            empty += w
        return zero, active

    return fold(roots)


def _groups(nodes):
    roots, children = _layout(nodes)

    def descendants(p):
        yield p
        for q in children[p]:
            yield from descendants(q)

    for p in roots:
        yield p, frozenset(descendants(p))


@dataclass(frozen=True)
class Schedule:
    first: tuple[bytes, ...]
    second: tuple[bytes, ...]

    def __add__(self, other):
        return Schedule(self.first + other.first, self.second + other.second)


class Batches:
    def __init__(self, support, schedule, expected=None):
        self.names = frozenset(support)
        for p in self.names:
            _valid(p)
        above = {a for p in self.names for a in prefixes(p)}
        if above & self.names:
            raise ValueError("comparable paths")
        self.nodes = self.names | above
        self.first = tuple(sorted(schedule.first))
        self.second = tuple(sorted(schedule.second))
        if len(set(self.first + self.second)) != len(self.first + self.second):
            raise ValueError("duplicate probe")
        if not set(self.first) <= above:
            raise ValueError("invalid first cut")
        self.residual, a = _price(self.nodes, set(self.first), False)
        if not set(self.second) <= above & self.residual:
            raise ValueError("invalid residual cut")
        zero, b = _price(self.residual, set(self.second), True)
        k = len(self.first)
        h = k + len(self.second)
        e = h + len(zero)
        self.profile = (k + max(a, _ordinary(self.residual).worst),
                        h + max(b, len(zero)), e, e)
        if expected is not None and tuple(expected) != self.profile:
            raise ValueError("wrong cost claim")

    def _tails(self, first, external):
        if not external and not any(first.values()):
            return (Tail(self.residual, self.second, self.profile[1] - len(first)),)
        zero = {p for p, m in first.items() if m == 0}
        clear = {a for p, m in first.items() if m for a in prefixes(p)}
        clear.update(p for p, m in first.items() if m > 1)
        live = {p for p in self.nodes if p not in clear and p not in zero and
                not any(a in zero for a in prefixes(p))}
        return tuple(_one(group) if first.get(p) == 1 else _ordinary(group)
                     for p, group in _groups(live))

    def run(self, read, external=False):
        """read receives (operation, path) pairs and returns answers in order.

        count -> nonnegative integer. present -> bool. One consistent snapshot.
        external indicates first-round deviation in another independent task.
        """
        trace = []

        def ask(queries):
            trace.append(len(queries))
            result = tuple(read(queries)) if queries else ()
            if len(queries) != len(result):
                raise ValueError("incomplete batch")
            for (op, _), v in zip(queries, result):
                if op == 'count':
                    if type(v) is not int or v < 0:
                        raise ValueError("bad count")
                elif type(v) is not bool:
                    raise ValueError("bad presence")
            return result

        def counts(paths):
            return dict(zip(paths, ask(tuple(('count', p) for p in paths)), strict=True))

        first = counts(self.first)
        tails = self._tails(first, external)
        second = counts(tuple(sorted(p for tail in tails for p in tail.cuts)))
        final = sorted(p for tail in tails for p in tail.last(second))
        result = ask(tuple(('count' if p in self.names else 'present', p) for p in final))
        return not any(result), tuple(trace)

    def validate(self, index, external=False):
        def read(queries):
            for op, p in queries:
                if op == 'count':
                    index.work['shape'] += 1
                    yield index.counts[p]
                else:
                    yield index.leaf(p) is not None
        return self.run(read, external)
