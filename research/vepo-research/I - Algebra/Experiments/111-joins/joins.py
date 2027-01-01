"""Exact finite game on beliefs about token equality partitions."""

from collections import Counter, defaultdict
from itertools import combinations


def _partitions(n):
    if not n:
        yield ()
        return
    for p in _partitions(n-1):
        for i in range(max(p, default=-1)+2):
            yield p+(i,)


def _canon(labels):
    rename = {}
    return tuple(rename.setdefault(i, len(rename)) for i in labels)


def _indices(m):
    while m:
        bit = m & -m
        yield bit.bit_length()-1
        m ^= bit


class Universe:
    """Build once for a small fixed number of token slots."""

    def __init__(self, n):
        if type(n) is not int or n < 0:
            raise ValueError('invalid size')
        self.n = n
        self.worlds = tuple(_partitions(n))
        self.full = (1 << len(self.worlds))-1
        self.pairs = tuple(combinations(range(n), 2))
        self.yes = {(i, j): sum(1 << k for k, p in enumerate(self.worlds) if p[i] == p[j])
                    for i, j in self.pairs}
        columns = []
        for j in range(n):
            cells = defaultdict(int)
            keys = [_canon(p[:j]+p[j+1:]) for p in self.worlds]
            for i, key in enumerate(keys):
                cells[key] |= 1 << i
            columns.append([cells[key] for key in keys])
        todo = [self.full]
        self.queries = {}
        self.reset = {}
        while todo:
            b = todo.pop()
            if b in self.queries:
                continue
            moves = []
            for pair, mask in self.yes.items():
                child = b & mask
                if child and child != b:
                    moves.append((pair, child, b ^ child))
                    todo.extend([child, b ^ child])
            self.queries[b] = moves
            targets = []
            for col in columns:
                after = 0
                for i in _indices(b):
                    after |= col[i]
                targets.append(after)
            self.reset[b] = tuple(targets)
        self.states = sorted(self.queries, key=int.bit_count)

    def facts(self, equal=(), different=()):
        b = self.full
        for same, pairs in [(True, equal), (False, different)]:
            for i, j in pairs:
                mask = self.yes[min(i, j), max(i, j)]
                b &= mask if same else self.full ^ mask
        if not b:
            raise ValueError('inconsistent facts')
        return b

    def constraint(self, groups):
        if len(groups) != self.n:
            raise ValueError('wrong arity')
        return self.facts((i, j) for i, j in self.pairs if groups[i] == groups[j])

    def lower(self, belief, groups):
        """Static terminal connectivity bound for one partition."""
        target = [(i, j) for i, j in self.pairs if groups[i] == groups[j]]
        equal = [p for p in self.pairs if belief & self.yes[p] == belief]
        best = 0
        for t in range(self.n):
            if self.n-1-2*t <= best:
                break
            for edits in combinations(range(self.n), t):
                b = belief
                for i in edits:
                    b = self.reset[b][i]
                if not b & self.constraint(groups):
                    continue
                labels = list(range(self.n))

                def count(edges):
                    for i, j in edges:
                        x, y = labels[i], labels[j]
                        if x != y:
                            labels[:] = [x if v == y else v for v in labels]
                    return len(set(labels))
                k = count((i, j) for i, j in equal if i not in edits and j not in edits)
                best = max(best, k-count(target)-2*t)
        return best


class Ranked:
    """One entry per increasingly coarse target partition, in priority order."""

    def __init__(self, universe, levels):
        self.u = u = universe
        self.levels = tuple(tuple(g) for g in levels)
        current = u.full
        fibers = []
        for g in self.levels:
            passes = u.constraint(g)
            if passes & ~current:
                raise ValueError('partitions must coarsen')
            fibers.append(current ^ passes)
            current = passes
        fibers.append(current)
        self.result = {b: i for b in u.states for i, mask in enumerate(fibers)
                       if b & mask == b}
        safe = set(self.result)
        self.work = Counter()
        while True:
            self.work['rounds'] += 1
            self.cost = {}
            self.ask = {}
            for b in u.states:
                if b in safe:
                    self.cost[b] = 0
                else:
                    d, pair = min((max(self.cost[x], self.cost[y])+1, p)
                                  for p, x, y in u.queries[b])
                    self.cost[b] = d
                    self.ask[b] = pair
            new = {b for b in safe if all(self.cost[t] <= 2 for t in u.reset[b])}
            if new == safe:
                break
            safe = new

    def repair(self, belief, compare):
        """Return refined belief and earliest failing level, None on success."""
        while belief in self.ask:
            a, b = self.ask[belief]
            result = compare(a, b)
            if type(result) is not bool:
                raise ValueError('boolean comparison required')
            self.work['queries'] += 1
            mask = self.u.yes[a, b]
            belief &= mask if result else self.u.full ^ mask
        i = self.result[belief]
        return belief, i if i < len(self.levels) else None
