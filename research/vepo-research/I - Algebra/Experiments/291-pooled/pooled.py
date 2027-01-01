"""Parallel decision profiles and certified three-batch transaction plans."""
from functools import cache
from itertools import product

from cushion import compile_forest
from triwave import Part, TriWave, _counts, _final, ordinary


def pareto(points):
    keep = []
    for p in sorted(set(points)):
        if not any(all(a <= b for a, b in zip(q, p, strict=True)) for q in keep):
            keep.append(p)
    return tuple(keep)


def join(left, right):
    return pareto(tuple(a + b for a, b in zip(p, q, strict=True))
                  for p in left for q in right)


def project(points):
    return pareto((max(p[:-1]), p[-1]) for p in points)


def profiles(table, rounds):
    """Exact small decision tables. Rows are (accept, *answers), first designated."""
    table = tuple(map(tuple, table))
    if (type(rounds) is not int or rounds < 1 or not table or not table[0][0] or
            any(len(row) != len(table[0]) or type(row[0]) is not bool for row in table)):
        raise ValueError("invalid decision table or rounds")
    cols = range(1, len(table[0]))
    inf = float('inf')

    def partition(rows, batch):
        parts = {}
        for i in rows:
            key = tuple(table[i][j] for j in batch)
            parts.setdefault(key, []).append(i)
        return tuple(map(tuple, parts.values()))

    @cache
    def cost(rows, r):
        if all(table[i][0] == table[rows[0]][0] for i in rows):
            return 0
        if not r:
            return inf
        active = [j for j in cols if len({table[i][j] for i in rows}) > 1]
        best = inf
        for bits in range(1, 1 << len(active)):
            batch = [j for k, j in enumerate(active) if bits >> k & 1]
            if len(batch) < best:
                best = min(best, len(batch) + max(cost(g, r-1) for g in partition(rows, batch)))
        return best

    points = []
    for assignment in product(range(rounds+1), repeat=len(cols)):
        rows = tuple(range(len(table)))
        paid = 0
        profile = []
        for t in range(1, rounds+1):
            batch = [j for j in cols if assignment[j-1] == t]
            paid += len(batch)
            blocks = partition(rows, batch)
            profile.append(paid + max(cost(g, rounds-t) for g in blocks))
            rows = blocks[0]
        if max(profile) < inf and all(table[i][0] for i in rows):
            points.append((*profile, paid))
    return pareto(points)


class Pooled(TriWave):
    """Three rounds on all hosts. Abstain unless the entire frontier is certified."""
    def __init__(self, support, outputs):
        super().__init__(support, outputs)
        roots = {x.path: x for x in compile_forest(self.names)}
        gaps = []
        for path, part in self.rest:
            if part.query is not None:
                tail = ordinary(self.groups[path])
                root = roots[path]
                if (root.rule != 'share' or tail.worst != root.worst + 1
                        or part.query == path):
                    raise ValueError("uncertified first-batch price")
                gaps.append((path, Part(None, ((tail,),), tail.worst)))
        self.frontier = tuple((self.worst + h, len(roots) + len(gaps) - h)
                              for h in range(len(gaps)+1))
        self._variants = []
        for h, (w, e) in enumerate(self.frontier):
            wait = dict(gaps[:h])
            parts = [(p, wait.get(p, part)) for p, part in self.rest]
            remaining = [(p, part.tails[0][0].nodes) for p, part in parts]
            if e + sum(len(nodes) for _, nodes in remaining) > w:
                raise ValueError("insufficient savings on the designated branch")
            self._variants.append((parts, remaining))

    def validate(self, index, point=0):
        parts, remaining = self._variants[point]
        active = self.first + [x for _, x in parts]
        first = _counts(index, [x.query for x in active if x.query is not None])
        if any(first[p] and p in self.names for p in first):
            return False, (len(first),)
        if not any(first.values()):
            counts = _counts(index, [p for p, _ in remaining])
            checks = [q for p, nodes in remaining if counts[p] for q in nodes]
        else:
            tails = [tail for x in active for tail in x.tails[min(first.get(x.query, 0), 2)]]
            counts = _counts(index, [p for tail in tails for p in tail.cuts])
            checks = [p for tail in tails for p in tail.last(counts)]
        ok, n = _final(index, checks, self.names)
        return ok, tuple(x for x in (len(first), len(counts), n) if x)

    def valid(self, index, *, adaptive=True):
        return self.validate(index)[0] if adaptive else super().valid(index, adaptive=False)
