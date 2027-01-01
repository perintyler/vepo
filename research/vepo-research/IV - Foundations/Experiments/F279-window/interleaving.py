"""Two-batch prefix discovery on known chains. See INTERLEAVING.md."""

from collections import Counter
from dataclasses import dataclass
from math import prod
from graphlib import CycleError, TopologicalSorter
from random import Random


@dataclass(frozen=True)
class Pool:
    words: int
    support: dict[tuple[int, ...], int]
    missing: tuple[tuple[int, ...], ...]
    transitions: int


@dataclass(frozen=True)
class Result:
    word: tuple[str, ...]
    sizes: tuple[int, ...]
    evidence: tuple
    pool: Pool


class Chains:
    def __init__(self, chains, span):
        if (type(chains) is not tuple or not 2 <= len(chains) <= 8
                or any(type(c) is not tuple or not c for c in chains)):
            raise ValueError("expected 2..8 nonempty chains")
        self.lengths = tuple(map(len, chains))
        self.n = sum(self.lengths)
        if self.n > 48 or type(span) is not int or span < len(chains):
            raise ValueError("at most 48 labels and span at least the chain count")
        self.chains = chains
        self.span = min(span, self.n)
        self._at = {}
        for i, chain in enumerate(chains):
            for j, x in enumerate(chain):
                if type(x) is not str or not x or x in self._at:
                    raise ValueError("expected distinct nonempty labels")
                self._at[x] = i, j

    def _vector(self, p):
        if (type(p) is not tuple or len(p) != len(self.chains)
                or any(type(x) is not int or not 0 <= x <= n
                       for x, n in zip(p, self.lengths))):
            raise ValueError("invalid prefix counts")

    def sample(self, size, seed):
        """Seeded uniform first batch without replacement, excluding the two ends."""
        if type(seed) is not int or type(size) is not int or not 0 <= size <= 20000:
            raise ValueError("expected integer seed and 0..20000 probes")
        space = prod(n + 1 for n in self.lengths)
        result = []
        for value in Random(seed).sample(range(1, space - 1), size):
            p = []
            for n in self.lengths:
                value, j = divmod(value, n + 1)
                p.append(j)
            result.append(tuple(p))
        return tuple(result)

    def _constraints(self, evidence):
        if type(evidence) is not tuple or len(evidence) > 20000:
            raise ValueError("expected at most 20000 evidence rows")
        hits = {}
        parents = {x: set() for x in self._at}
        seen = set()
        for row in evidence:
            if type(row) is not tuple or len(row) != 2:
                raise ValueError("expected (counts, explanation)")
            p, pair = row
            self._vector(p)
            if p in seen:
                raise ValueError("duplicate probe")
            seen.add(p)
            if pair is None:
                if sum(p) in hits:
                    raise ValueError("conflicting positive replies")
                hits[sum(p)] = p
            else:
                if (type(pair) is not tuple or len(pair) != 2
                        or any(type(x) is not str or x not in self._at for x in pair)):
                    raise ValueError("unknown failure explanation")
                x, y = pair
                a, i = self._at[x]
                b, j = self._at[y]
                if i < p[a] or j >= p[b]:
                    raise ValueError("pair does not refute the proposed prefix")
                parents[y].add(x)
        return hits, parents

    def analyze(self, evidence):
        """Count feasible words and the number supporting each interior prefix."""
        hits, parents = self._constraints(evidence)
        labels = tuple(self._at)
        idx = {x: i for i, x in enumerate(labels)}
        before = [set(map(idx.get, parents[x])) for x in labels]
        due = [self.n] * self.n
        end = set()
        for chain in self.chains:
            due[idx[chain[0]]] = self.span
            end.add(idx[chain[-1]])
            for x, y in zip(chain, chain[1:]):
                before[idx[y]].add(idx[x])
        for t, p in hits.items():
            for i, v in enumerate(p):
                if v:
                    x = idx[self.chains[i][v - 1]]
                    due[x] = min(due[x], t)

        children = [[] for _ in labels]
        for y, ps in enumerate(before):
            for x in ps:
                children[x].append(y)
        try:
            order = tuple(TopologicalSorter(dict(enumerate(before))).static_order())
        except CycleError as exc:
            raise ValueError("cyclic explanations") from exc
        descendants = [set() for _ in labels]
        for x in reversed(order):
            for y in children[x]:
                descendants[x].add(y)
                descendants[x].update(descendants[y])
            due[x] = min(due[x], self.n - len(descendants[x]))

        def tighten(bounds, t):
            # A deadline on a child is also an earlier deadline on its parents.
            for y in reversed(order):
                if bounds[y]:
                    for x in before[y]:
                        if bounds[x]:
                            bounds[x] = min(bounds[x], bounds[y] - 1)
                            if bounds[x] <= t:
                                return False
            return all(v > t + k for k, v in enumerate(sorted(v for v in bounds if v)))

        if not tighten(due, 0):
            raise ValueError("infeasible deadlines")
        zero = (0,) * len(self.chains)
        initial = zero, tuple(due)
        ways = [{initial: 1}]
        arcs = []
        trials = 0
        for t in range(1, self.n + 1):
            layer = Counter()
            links = []
            for state, count in ways[-1].items():
                p, limits = state
                for i, chain in enumerate(self.chains):
                    if p[i] == len(chain):
                        continue
                    if trials == 60000:
                        raise ValueError("analysis exceeded 60000 transitions")
                    trials += 1
                    q = p[:i] + (p[i] + 1,) + p[i + 1:]
                    if t in hits and hits[t] != q:
                        continue
                    x = idx[chain[p[i]]]
                    if any(limits[y] for y in before[x]):
                        continue
                    if x in end and t + self.span <= self.n:
                        continue
                    bounds = list(limits)
                    bounds[x] = 0
                    for y in children[x]:
                        bounds[y] = min(bounds[y], t + self.span)
                    if not tighten(bounds, t):
                        continue
                    nxt = q, tuple(bounds)
                    links.append((state, nxt))
                    layer[nxt] += count
            if not layer:
                raise ValueError("no compatible interleaving")
            ways.append(layer)
            arcs.append(links)

        suffix = {s: 1 for s in ways[-1]}
        support = Counter()
        for t in range(self.n, 0, -1):
            previous = Counter()
            for s, nxt in arcs[t - 1]:
                tail = suffix.get(nxt, 0)
                if tail:
                    previous[s] += tail
                    if t < self.n:
                        support[nxt[0]] += ways[t - 1][s] * tail
            suffix = previous
        missing = sorted(support.keys() - set(hits.values()), key=lambda p: (sum(p), p))
        return Pool(suffix[initial], dict(support), tuple(missing), trials)

    def _read_word(self, evidence):
        hits, parents = self._constraints(evidence)
        word = []
        p = (0,) * len(self.chains)
        for t in range(1, self.n + 1):
            q = self.lengths if t == self.n else hits.get(t)
            if q is None or any(x < y for x, y in zip(q, p)):
                raise ValueError("missing or inconsistent positive prefix")
            i = next(j for j in range(len(p)) if p[j] != q[j])
            word.append(self.chains[i][p[i]])
            p = q
        pos = {x: i for i, x in enumerate(word)}
        if any(not 1 <= pos[y] - pos[x] <= self.span for y in parents for x in parents[y]):
            raise ValueError("explanation contradicts recovered word")
        for j in range(self.n - self.span + 1):
            if len({self._at[x][0] for x in word[j:j + self.span]}) != len(self.chains):
                raise ValueError("recovered word violates the density bound")
        return tuple(word)

    def recover(self, first, check, *, budget=20000, width=20000):
        """Test the supplied batch, then all still possible unseen prefixes."""
        if (type(first) is not tuple or not callable(check)
                or any(type(v) is not int or not 0 <= v <= 20000 for v in (budget, width))):
            raise ValueError("invalid first batch, checker or limits")
        sizes = []

        def ask(batch):
            if len(batch) > width or sum(sizes) + len(batch) > budget:
                raise ValueError("batch exceeds remaining limits")
            if not batch:
                return ()
            for p in batch:
                self._vector(p)
            if len(set(batch)) != len(batch):
                raise ValueError("duplicate probe")
            sizes.append(len(batch))
            replies = check(batch)
            if type(replies) is not tuple or len(replies) != len(batch):
                raise ValueError("expected a tuple with one reply per probe")
            return tuple(zip(batch, replies))

        evidence = ask(first)
        pool = self.analyze(evidence)
        evidence += ask(pool.missing)
        return Result(self._read_word(evidence), tuple(sizes), evidence, pool)
