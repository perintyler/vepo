"""Minimax equality-only verification of multiple homogeneous token groups."""

from collections import Counter
from functools import cache


def _maximum(blocks, adj, weights, work):
    """Return the maximum independent weight and intersection of all optima."""
    @cache
    def solve(active):
        work['subproblems'] += 1
        if not active:
            return 0, frozenset()
        isolated = frozenset(x for x in active if adj[x].isdisjoint(active))
        if isolated:
            value, core = solve(active-isolated)
            return value+sum(weights[x] for x in isolated), core | isolated
        root = max(active, key=lambda x: (len(adj[x] & active), -x))
        part = {root}
        stack = [root]
        while stack:
            fresh = adj[stack.pop()] & active - part
            stack.extend(fresh)
            part.update(fresh)
        if len(part) < len(active):
            a, i = solve(frozenset(part))
            b, j = solve(active-part)
            return a+b, i | j
        a, i = solve(active-{root})
        b, j = solve(active-{root}-adj[root])
        b += weights[root]
        j = j | {root}
        if a == b:
            return a, i & j
        return (a, i) if a > b else (b, j)
    result = solve(frozenset(blocks))
    solve.cache_clear()
    return result


class Colors:
    """The observer asks if each group is internally constant.

    groups[i] is an integer group ID. Supply known equal and different
    pairs of slots only within groups. No token identities are stored.
    """

    def __init__(self, groups, equal=(), different=()):
        self.groups = tuple(groups)
        if any(type(i) is not int for i in self.groups):
            raise ValueError('integer groups required')
        self.work = Counter()
        self._blocks = {}
        self._adj = {}
        self._where = {}
        self._next = 0
        self._goal = len(self.groups)+len(set(self.groups))
        for i in range(len(self.groups)):
            self._fresh(i)
        for a, b in equal:
            self._observe(a, b, True)
        for a, b in different:
            self._observe(a, b, False)

    def _fresh(self, i):
        key = self._next
        self._next += 1
        self._where[i] = key
        self._blocks[key] = {i}
        self._adj[key] = set()

    def _key(self, i):
        if type(i) is not int or i not in self._where:
            raise IndexError('bad slot')
        return self._where[i]

    def _observe(self, a, b, result):
        x, y = self._key(a), self._key(b)
        if self.groups[a] != self.groups[b] or type(result) is not bool:
            raise ValueError('invalid observation')
        if not result:
            if x == y:
                raise ValueError('inconsistent disequality')
            self._adj[x].add(y)
            self._adj[y].add(x)
        elif x != y:
            if y in self._adj[x]:
                raise ValueError('inconsistent equality')
            for i in self._blocks.pop(y):
                self._where[i] = x
                self._blocks[x].add(i)
            for z in self._adj.pop(y):
                self._adj[z].remove(y)
                self._adj[z].add(x)
                self._adj[x].add(z)

    def _reset(self, i):
        x = self._key(i)
        self._blocks[x].remove(i)
        if not self._blocks[x]:
            del self._blocks[x]
            for z in self._adj.pop(x):
                self._adj[z].remove(x)
        self._fresh(i)

    def _solve(self):
        w = {x: len(v)+1 for x, v in self._blocks.items()}
        m, core = _maximum(self._blocks, self._adj, w, self.work)
        return m-self._goal, core

    def needed(self):
        """Minimum worst-case inspections now with two per future overwrite."""
        return max(0, self._solve()[0])

    def repair(self, compare):
        while True:
            d, core = self._solve()
            if d <= 0:
                return not any(self._adj.values())
            first = {}
            for b in sorted(min(self._blocks[x]) for x in core):
                g = self.groups[b]
                if g in first:
                    a = first[g]
                    break
                first[g] = b
            else:
                raise AssertionError('no core pair')
            self._observe(a, b, compare(a, b))
            self.work['queries'] += 1

    def step(self, i, compare):
        if self.needed():
            raise ValueError('repair first')
        self._reset(i)
        assert self.needed() <= 2
        return self.repair(compare)
