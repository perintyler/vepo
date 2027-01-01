"""What passing schedules certify about possible reorderings. See PASSING.md."""

from dataclasses import dataclass
from itertools import combinations
from graphlib import TopologicalSorter

from reordering import Schedule, Route


@dataclass(frozen=True)
class Obstruction:
    forbidden: tuple
    start: tuple[str, ...]
    target: tuple[str, ...]
    route: Route


def _check(free, checkpoints):
    if (type(free) is not tuple or type(checkpoints) is not tuple
            or len(free) < 2 or not checkpoints):
        raise ValueError("need at least two other actions and one checkpoint")
    Schedule(free + checkpoints, checkpoints)


def _cut(free, checkpoints, mask):
    left, right = [], []
    for i, x in enumerate(free):
        (left if (i & mask).bit_count() % 2 else right).append(x)
    return tuple(left) + checkpoints + tuple(right)


def parity(free, checkpoints, mask):
    """One independent history given a sampled mask on stable action indices."""
    _check(free, checkpoints)
    if type(mask) is not int or not 0 <= mask < 1 << (len(free) - 1).bit_length():
        raise ValueError("mask outside the action label width")
    return _cut(free, checkpoints, mask)


def design(free, checkpoints):
    """Choose the shorter of a binary design and an aligned gap design."""
    _check(free, checkpoints)
    if len(checkpoints) == 2:
        return tuple(checkpoints[:1] + xs + checkpoints[1:] for xs in (free, free[::-1]))
    width = (len(free) - 1).bit_length()
    if width <= len(checkpoints):
        return tuple(_cut(free, checkpoints, mask)
                     for mask in (0, *(1 << i for i in range(width))))
    return tuple(checkpoints[:i] + free + checkpoints[i:] for i in range(len(checkpoints) + 1))


def _cycle(nodes, edges):
    """Find a directed simple cycle, retaining the chosen gap of each edge."""
    active = []
    done = set()

    def visit(x):
        active.append(x)
        for y in nodes:
            if (x, y) not in edges:
                continue
            if y in active:
                path = active[active.index(y):] + [y]
                return [(a, b, edges[a, b]) for a, b in zip(path, path[1:])]
            if y not in done:
                cycle = visit(y)
                if cycle:
                    return cycle
        active.pop()
        done.add(x)
        return None

    for x in nodes:
        if x not in done:
            cycle = visit(x)
            if cycle:
                return cycle
    return None


class Panel:
    def __init__(self, free, checkpoints, passed):
        _check(free, checkpoints)
        if type(passed) is not tuple or not passed:
            raise ValueError("at least one positive history required")
        self.free = free
        self.chain = checkpoints
        self.passed = passed
        self._columns = [dict.fromkeys(free, 0) for _ in checkpoints]
        self._states = [set() for _ in range(len(checkpoints) + 1)]
        model = Schedule(free + checkpoints, checkpoints)
        for i, w in enumerate(passed):
            model.verify(w, w, Route(True, ()))
            present = set()
            gap = 0
            self._states[0].add(frozenset())
            for x in w:
                if x in checkpoints:
                    for y in present:
                        self._columns[gap][y] |= 1 << i
                    gap += 1
                else:
                    present.add(x)
                self._states[gap].add(frozenset(present))

    def _guard(self, g, yes, no):
        left = self.chain[g-1:g] if g else ()
        return yes + left, no + self.chain[g:g+1]

    def _witness(self, rules, start, target):
        model = Schedule(self.free + self.chain, self.chain, rules)
        for order in self.passed:
            model.verify(order, order, Route(True, ()))
        route = model.plan(start, target)
        if route.connected or not model.verify(start, target, route):
            raise AssertionError("failed to reproduce obstruction")
        return Obstruction(rules, start, target, route)

    def _lock(self, cycle):
        def outside(gap):
            graph = TopologicalSorter()
            for x in self.free:
                graph.add(x)
            for x, y, g in cycle:
                if g == gap:
                    graph.add(y, x)
            return tuple(graph.static_order())

        rules = tuple(self._guard(g, (y,), (x,)) for x, y, g in cycle)
        return self._witness(rules, outside(0) + self.chain,
                             self.chain + outside(len(self.chain)))

    def obstruction(self):
        """Return a compatible disconnected model, or None for universal connectivity."""
        all_rows = (1 << len(self.passed)) - 1
        for k, columns in enumerate(self._columns):
            classes = {}
            for x, code in columns.items():
                if all_rows ^ code in classes:
                    y = classes[all_rows ^ code][0]
                    rest = tuple(z for z in self.free if z not in (x, y))
                    t = self.chain[k]
                    rules = (((x, y), (t,)), ((t,), (x, y)))
                    return self._witness(rules, (x,) + self.chain + (y,) + rest,
                                         (y,) + self.chain + (x,) + rest)
                classes.setdefault(code, []).append(x)

            for code, nodes in classes.items():
                edges = {}
                for g in (k, k+1):
                    for x in nodes:
                        for y in nodes:
                            if x == y or any(y in s and x not in s for s in self._states[g]):
                                continue
                            # At an empty exterior side all edges are available.
                            # A cycle entirely on that side would only force a value.
                            if k == 0 and code == 0:
                                if g == 1:
                                    return self._lock([(x, y, 1), (y, x, 0)])
                            elif k + 1 == len(self.chain) and code == all_rows:
                                if g == k:
                                    return self._lock([(x, y, k), (y, x, k+1)])
                            else:
                                edges[x, y] = g
                cycle = _cycle(nodes, edges)
                if cycle:
                    return self._lock(cycle)
        return None

    def strongest(self):
        """Forbid every unobserved pair pattern at each gap, subject to Schedule limits."""
        rules = []
        for g, states in enumerate(self._states):
            for pair in combinations(self.free, 2):
                seen = {tuple(x for x in pair if x in s) for s in states}
                for yes in ((), pair[:1], pair[1:], pair):
                    if yes not in seen:
                        no = tuple(x for x in pair if x not in yes)
                        rules.append(self._guard(g, yes, no))
                        if len(rules) > 512:
                            raise ValueError("inferred rules exceed Schedule limit")
        return Schedule(self.free + self.chain, self.chain, tuple(rules))
