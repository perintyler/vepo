"""Compile one preliminary count per component when two rounds fall short."""
from dataclasses import dataclass

from bulk import Bulk
from cushion import compile_forest
from guards import prefixes
from twowave import Policy, _attach, _combine, _pareto, _NEVER


def _parent(p):
    return p.rpartition(b'/')[0]


def _tree(nodes):
    children = {p: [] for p in nodes}
    roots = []
    for p in sorted(nodes):
        q = _parent(p)
        (children[q] if q in nodes else roots).append(p)
    return roots, children


@dataclass(frozen=True)
class Tail:
    nodes: frozenset
    cuts: tuple
    worst: int
    singleton: bool = False

    def last(self, counts):
        if self.singleton:
            # Keep the connected block identified by the answers.
            return {p for p in self.nodes if all(
                (p == q or p.startswith(q+b'/')) == bool(counts[q]) for q in self.cuts)}
        clear = {a for q in self.cuts if counts[q] for a in prefixes(q)}
        zero = {q for q in self.cuts if not counts[q]}
        return {p for p in self.nodes if p not in clear and p not in zero
                and all(a not in zero for a in prefixes(p))}


def ordinary(nodes):
    """Arbitrary residual forest. A bottom obligation takes one direct test."""
    roots, children = _tree(nodes)

    def solve(row):
        table = [Policy((), 0, _NEVER)]
        for p in row:
            child = (_pareto(_attach(p, solve(children[p]))) if children[p]
                     else [Policy((), 1, _NEVER)])
            table = _pareto(_combine(table, child))
        return table

    x = min(solve(roots), key=lambda x: (x.worst, x.empty))
    return Tail(frozenset(nodes), x.cuts, x.worst)


def singleton(nodes):
    """Exactly one host file under the root of this complete target subtree."""
    roots, children = _tree(nodes)
    if len(roots) != 1 or not children[roots[0]]:
        raise ValueError("need an internal root")
    # For a cap on block size, minimize cuts then open block size.
    def split(p, limit):
        pieces = []
        cuts = []
        weight = 1
        for child in children[p]:
            if not children[child]:
                weight += 1
            else:
                amount, more = split(child, limit)
                if amount > limit:
                    return amount, ()
                cuts.extend(more)
                pieces.append((amount, child))
                weight += amount
        for amount, child in sorted(pieces, reverse=True):
            if weight <= limit:
                break
            weight -= amount
            cuts.append(child)
        return weight, tuple(cuts)

    best = Tail(frozenset(nodes), (), len(nodes), True)
    for limit in range(1, len(nodes)):
        amount, cuts = split(roots[0], limit)
        if amount <= limit and limit + len(cuts) < best.worst:
            best = Tail(best.nodes, cuts, limit + len(cuts), True)
    return best


@dataclass(frozen=True)
class Part:
    query: bytes | None
    tails: tuple
    cost: int


def _part(group, budget, initial=False):
    nodes = frozenset(group)
    fixed = ordinary(nodes)
    if not initial and fixed.worst <= budget:
        return Part(None, ((fixed,),), fixed.worst)
    for cut in sorted(nodes, key=lambda p: (p.count(b'/'), p), reverse=not initial):
        below = {p for p in nodes if p.startswith(cut+b'/')}
        if not below:
            continue
        if initial and below | {cut} != nodes:
            continue
        rest = nodes - below - {cut}
        zero = ordinary(rest)
        if zero.worst >= budget:
            continue
        sides = ordinary(rest - set(prefixes(cut)))
        many = ordinary(below)
        if sides.worst + many.worst >= budget:
            continue
        one = singleton(below | {cut})
        cost = 1 + max(zero.worst, sides.worst + max(one.worst, many.worst))
        if cost <= budget:
            return Part(cut, ((zero,), (sides, one), (sides, many)), cost)
    raise ValueError("no matching preliminary count")


def _counts(index, keys):
    result = {p: index.counts[p] for p in keys}
    index.work['shape'] += len(result)
    return result


def _final(index, nodes, names):
    tests = [index.check(index.counts[p] == 0) if p in names else index.leaf(p) is None
             for p in nodes]
    return all(tests), len(tests)


class TriWave(Bulk):
    """Compile or abstain. Expose both worst-only and joint work policies."""
    def __init__(self, support, outputs):
        names = self.names = frozenset(support)
        super().__init__(names, outputs)
        forest = compile_forest(names)
        self.worst = sum(t.worst for t in forest)
        self.parts, self.first, self.rest = [], [], []
        self.groups = {}
        for t in forest:
            nodes = frozenset(p for p in names if p.split(b'/')[0] == t.path)
            nodes |= {a for p in nodes for a in prefixes(p)}
            self.groups[t.path] = nodes
            part = _part(nodes, t.worst)
            self.parts.append(part)
            if t.rule == 'mixed':
                self.first.append(_part(nodes, t.worst, True))
            elif t.rule == 'terminal':
                self.first.append(Part(t.path, ((),), 1))
            else:
                self.rest.append((t.path, part))
        self.joint = len(forest) + sum(len(self.groups[p]) for p, _ in self.rest) <= self.worst

    def validate(self, index, joint=True):
        trace = []
        tails = []
        parts = self.parts
        if joint:
            if not self.joint:
                raise ValueError("insufficient credit for joint policy")
            first = _counts(index, [x.query for x in self.first])
            trace.append(len(first))
            if any(first[p] and p in self.names for p in first):
                return False, tuple(trace)
            if not any(first.values()):
                counts = _counts(index, [p for p, _ in self.rest])
                trace.append(len(counts))
                ok, n = _final(index, [q for p in counts if counts[p]
                                       for q in self.groups[p]], self.names)
                return ok, tuple(x for x in (*trace, n) if x)
            for x in self.first:
                tails.extend(x.tails[min(first[x.query], 2)])
            parts = [x for _, x in self.rest]
        initial = _counts(index, [x.query for x in parts if x.query is not None])
        trace.append(len(initial))
        for x in parts:
            tails.extend(x.tails[min(initial.get(x.query, 0), 2)])
        counts = _counts(index, [q for tail in tails for q in tail.cuts])
        trace.append(len(counts))
        ok, n = _final(index, [p for tail in tails for p in tail.last(counts)], self.names)
        return ok, tuple(x for x in (*trace, n) if x)

    def valid(self, index, *, adaptive=True):
        if not adaptive:
            return super().valid(index, adaptive=False)
        return self.validate(index, self.joint)[0]
