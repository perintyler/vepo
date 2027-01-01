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
class Domain:
    possible: tuple[tuple[int, int], ...]
    missing: tuple[tuple[int, int], ...]
    edges: int


@dataclass(frozen=True)
class Result:
    word: tuple[str, ...]
    sizes: tuple[int, ...]
    evidence: tuple
    pool: Pool | Domain


class _Planner:
    def __init__(self, chains, span, *, max_actions):
        if (type(chains) is not tuple or not 2 <= len(chains) <= 8
                or any(type(c) is not tuple or not c for c in chains)):
            raise ValueError("expected 2..8 nonempty chains")
        self.lengths = tuple(map(len, chains))
        self.n = sum(self.lengths)
        if self.n > max_actions or type(span) is not int or span < len(chains):
            raise ValueError(f"at most {max_actions} labels and span at least the chain count")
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


class Chains(_Planner):
    def __init__(self, chains, span):
        super().__init__(chains, span, max_actions=48)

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


def _implications(graph):
    """Condense the implication graph, then propagate reachability bitsets."""
    # Iterative DFS with ~v as the exit marker for vertex v.
    order = []
    seen = set()
    for root in range(len(graph)):
        if root in seen:
            continue
        stack = [root]
        while stack:
            v = stack.pop()
            if v < 0:
                order.append(~v)
            elif v not in seen:
                seen.add(v)
                stack.append(~v)
                stack.extend(graph[v])

    component = [-1] * len(graph)
    groups = []
    for root in reversed(order):
        if component[root] >= 0:
            continue
        group = []
        stack = [root]
        while stack:
            v = stack.pop()
            if component[v] < 0:
                component[v] = len(groups)
                group.append(v)
                # Every edge has its contrapositive. This gives the transpose.
                stack.extend(u ^ 1 for u in graph[v ^ 1])
        groups.append(group)

    for v in range(0, len(graph), 2):
        if component[v] == component[v ^ 1]:
            raise ValueError("no compatible interleaving")

    reach = [0] * len(groups)
    for k in reversed(range(len(groups))):
        mask = 1 << k
        for v in groups[k]:
            for u in graph[v]:
                mask |= reach[component[u]]
        reach[k] = mask
    forced_false = [
        bool(reach[component[v]] & (1 << component[v ^ 1]))
        for v in range(len(graph))
    ]
    return component, forced_false


class TwoChains(_Planner):
    """Plan an all-positive audit without enumerating or counting orders."""

    def __init__(self, chains, span):
        super().__init__(chains, span, max_actions=128)
        if len(chains) != 2:
            raise ValueError("expected exactly two chains")

    def analyze(self, evidence):
        hits, parents = self._constraints(evidence)
        a, b = self.lengths
        # Even literal 2*((i-1)*b+j) denotes A_i before B_j, one-based.
        # Flip the low bit for negation. Literals 0 and 1 mean true and false.
        graph = [set() for _ in range(2 * a * b + 2)]
        graph[1].add(0)

        def imply(p, q):
            if p != 1 and q != 0 and p != q:
                graph[p].add(q)
                graph[q ^ 1].add(p ^ 1)

        def by(chain, i, t):
            """The i-th action on this chain has occurred by rank t."""
            if i == 0:
                return 0
            if t < i or i > self.lengths[chain]:
                return 1
            j = t + 1 - i
            if j > self.lengths[1 - chain]:
                return 0
            row, col = (j, i) if chain else (i, j)
            return 2 * ((row - 1) * b + col) + chain

        def deadline(chain, i, target, j):
            # The earliest true antecedent gives the tightest bound.
            for t in range(i, i + self.lengths[1 - chain] + 1):
                imply(by(chain, i, t), by(target, j, t + self.span))

        # Monotone rows and columns encode the two internal chain orders.
        for i in range(1, a + 1):
            for j in range(1, b + 1):
                t = i + j - 1
                imply(by(0, i, t), by(0, i, t + 1))
                imply(by(0, i, t), by(0, i - 1, t - 1))
        for chain, length in enumerate(self.lengths):
            imply(0, by(chain, 1, self.span))
            imply(0, by(chain, length, self.n - self.span) ^ 1)
            for i in range(1, length):
                deadline(chain, i, chain, i + 1)

        for t, (i, j) in hits.items():
            imply(0, by(0, i, t))
            imply(0, by(1, j, t))
        targets = {}
        for later, sources in parents.items():
            target, j = self._at[later]
            for earlier in sources:
                chain, i = self._at[earlier]
                if target == chain:
                    raise ValueError("reversed chain order")
                targets.setdefault((chain, i + 1), []).append(j + 1)
        for (chain, i), indices in targets.items():
            # The first target controls precedence and the last controls span.
            imply(0, by(chain, i, i + min(indices) - 1))
            deadline(chain, i, 1 - chain, max(indices))

        component, false = _implications(graph)
        possible = []
        for t in range(1, self.n):
            for i in range(max(0, t - b), min(a, t) + 1):
                p = by(0, i, t)
                q = by(0, i + 1, t)
                # For exactly i actions require p and not q. Since q implies
                # p, the only joint obstruction is mutual implication.
                if not false[p] and not false[q ^ 1] and component[p] != component[q]:
                    possible.append((i, t - i))
        missing = tuple(p for p in possible if sum(p) not in hits)
        return Domain(tuple(possible), missing, sum(map(len, graph)))
