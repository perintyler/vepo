"""Fused execution of exact histories from empty with invariant support."""
from collections import Counter, defaultdict

from elide import Program
from guards import Leaf, _valid, prefixes


class Bulk:
    def __init__(self, support, outputs):
        names = set(support)
        for p in names:
            _valid(p)
        above = {a for p in names for a in prefixes(p)}
        if names & above:
            raise ValueError("comparable names")
        self._updates = tuple(sorted(outputs.items()))
        if any(p not in names or not isinstance(x, Leaf) for p, x in self._updates):
            raise ValueError("invalid outputs")
        self._increments = tuple(Counter(
            a for p, _ in self._updates for a in (*prefixes(p), p)).items())
        groups = defaultdict(list)
        for p in sorted(names | above):
            groups[p.split(b'/', 1)[0]].append((p, p in names))
        self._groups = tuple(map(tuple, groups.values()))

    @classmethod
    def compile(cls, scripts):
        """Reject if paths to the largest vertex have different supports."""
        program = Program(scripts)
        must, may, trees = {-1: set()}, {-1: set()}, {-1: {}}
        for (u, v), row in program.jobs.items():
            names = {p for p, *_ in row}
            common = must[u] | names
            must[v] = must.get(v, common) & common
            may.setdefault(v, set()).update(may[u] | names)
            if v not in trees:
                tree = trees[v] = trees[u].copy()
                for p, _, new, _ in row:
                    if new is None:
                        del tree[p]
                    else:
                        tree[p] = new
        end = max(must)
        if must[end] != may[end]:
            raise ValueError("path-dependent support")
        return cls(must[end], trees[end])

    def valid(self, index, *, adaptive=True):
        for group in self._groups:
            p, terminal = group[0]
            if adaptive and not terminal and index.check(index.counts[p] == 0):
                continue
            for key, target in group:
                if target:
                    if not index.check(index.counts[key] == 0):
                        return False
                elif index.leaf(key) is not None:
                    return False
        return True

    def execute(self, index, *, adaptive=True):
        """Exclusive well-formed Index. Reject before any mutation of tree data."""
        if not self.valid(index, adaptive=adaptive):
            return False
        index.files.update(self._updates)
        index.work['write'] += len(self._updates)
        for key, delta in self._increments:
            index.counts[key] += delta
        index.work['count_update'] += len(self._increments)
        return True
