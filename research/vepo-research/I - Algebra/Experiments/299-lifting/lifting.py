"""Recover named three-round count schedules from the GROVE recurrence."""
from dataclasses import dataclass
from functools import cached_property

from batches import Batches, Schedule
from grove import NEG, _attach, _best, _local, _merge, _pair, _positive, _root, price, two
from guards import _valid, prefixes
from pooled import pareto

_EMPTY = Schedule((), ())


@dataclass(frozen=True)
class Node:
    path: bytes
    children: tuple

    @cached_property
    def tree(self):
        return tuple(x.tree for x in self.children)


def _node(p, children):
    return Node(p, tuple(sorted(children, key=lambda n: (n.tree, n.path))))


def _forest(paths):
    paths = set(paths)
    for p in paths:
        _valid(p)
    children = {b'': set()}
    for p in paths:
        parent = b''
        for q in (*prefixes(p), p):
            children.setdefault(parent, set()).add(q)
            parent = q
    if paths & children.keys():
        raise ValueError("comparable names")

    def build(p):
        return _node(p, (build(q) for q in children.get(p, ())))
    return build(b'').children


def _preferred(row, key, cost, cuts, children):
    if key not in row or cost < row[key][0]:
        row[key] = cost, cuts, children


def _first(n):
    """Each surviving shape travels with a compatible actual named tree."""
    row = {(0, ()): (NEG, (), ())}
    for child in n.children:
        values = _first(child)
        nxt = {}
        for (k, shapes), (a, cuts, live) in row.items():
            w = sum(price(x)[0] for x in shapes)
            for (h, z), (b, more, branch) in values.items():
                key = shapes if z is None else tuple(sorted((*shapes, z)))
                children = live if branch is None else (*live, branch)
                _preferred(nxt, (k+h, key), _pair(w, a, price(z)[0], b),
                           cuts + more, children)
        row = nxt
    result = {}
    for (k, z), (a, cuts, live) in row.items():
        result[k, z] = a, cuts, _node(n.path, live)
        if n.children:
            _preferred(result, (k+1, None), max(a, _positive(z)), (n.path, *cuts), None)
    return result


def _second(n):
    """All required two-round costs with one named cut set each."""
    if n is None:
        return {(0, 0, NEG): ()}
    if not n.children:
        return {(0, 1, NEG): ()}
    row = {(0, 0, NEG): ()}
    for child in n.children:
        nxt = {}
        for (j, f, b), more in _second(child).items():
            for (h, e, a), cuts in row.items():
                nxt.setdefault((h+j, e+f, _pair(e, a, f, b)), cuts+more)
        row = {key: nxt[key] for key in _best(nxt)}
    result = {}
    for key, cuts in row.items():
        normal, marked = _attach((key,))
        result.setdefault(normal, cuts)
        result.setdefault(marked, (n.path, *cuts))
    return {key: result[key] for key in _best(result)}


def _choices(n, cap):
    witnesses = {}
    for (k, shape), (a, cuts, live) in _first(n).items():
        w, tight = price(shape)
        if k + max(w, a) <= cap:
            for triple in two(shape):
                witnesses.setdefault((k, w, tight, a, *triple), (cuts, live))
    row = {}
    for state in _best(witnesses):
        cuts, live = witnesses[state]
        row[state] = Schedule(cuts, _second(live)[state[-3:]])
    return row


def _root_schedule(n, target):
    value, k, _, _ = target
    if k == 1:
        return Schedule((n.path,), ())
    if k == 2:
        for i, child in enumerate(n.children):
            rest = n.tree[:i] + n.tree[i+1:]
            side = sum(price(t)[0] for t in rest)
            for (h, z), (a, cuts, _) in _first(child).items():
                if h != 1:
                    continue
                live = rest if z is None else tuple(sorted((*rest, z)))
                if 2 + max(_positive(live), side+a) == value:
                    return Schedule((n.path, *cuts), ())
        raise ValueError("missing two-cut witness")
    a, cuts, _ = _first(n)[k, None]
    if k + a != value:
        raise ValueError("wrong root price")
    return Schedule(cuts, ())


def _plans(n):
    if not n.children:
        return {(1, 1, 1, 1): _EMPTY}
    base = sum(map(_local, n.tree))
    roots = list(_root(n.tree, base+1))
    result = {point: _root_schedule(n, point) for point in roots}
    limit = roots[0][0]-1
    todo = base
    row = {(0, 0, 1, NEG, 0, 0, NEG): _EMPTY}
    for child in n.children:
        w = _local(child.tree)
        todo -= w
        other = _choices(child, w + limit-base)
        nxt = {}
        for u, left in row.items():
            for v, right in other.items():
                for state in _merge((u,), (v,), limit-todo):
                    nxt.setdefault(state, left+right)
        row = {key: nxt[key] for key in _best(nxt)}
    for (k, w, tight, a, h, e, b), plan in row.items():
        first = k + max(a, w+tight)
        for i, (_, cost, active) in enumerate(_attach(((h, e, b),))):
            point = first, k+max(cost, active), k+cost, k+cost
            result.setdefault(point, plan+Schedule((), (n.path,) if i else ()))
    return {p: result[p] for p in pareto(result)}


def recover(paths):
    """Map every retained three-round profile to a checked schedule."""
    paths = frozenset(paths)
    result = {(0, 0, 0, 0): _EMPTY}
    for root in _forest(paths):
        merged = {}
        for p, right in _plans(root).items():
            for q, left in result.items():
                key = tuple(x+y for x, y in zip(p, q))
                merged.setdefault(key, left+right)
        result = {p: merged[p] for p in pareto(merged)}
    for point, plan in result.items():
        Batches(paths, plan, point)
    return result
