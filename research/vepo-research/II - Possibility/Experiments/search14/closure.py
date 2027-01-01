"""Bounded exact ranking of binary edits under mixed two- and three-literal rules."""

from collections import deque
from dataclasses import dataclass
from heapq import heappop, heappush
from itertools import count


@dataclass
class Work:
    subproblems: int = 0
    arc_visits: int = 0
    rejected: int = 0
    tied: int = 0
    max_subproblems: int = 5000
    max_visits: int = 20_000_000

    def visit(self):
        if self.arc_visits >= self.max_visits:
            raise OverflowError("residual arc limit")
        self.arc_visits += 1


def _bit(v):
    return 1 << (abs(v) - 1)


def _holds(clause, mask):
    return any(bool(mask & _bit(v)) == (v > 0) for v in clause)


def _cut(gains, rules, on, off, work):
    """Relax to implications. Source-side variables are selected."""
    if work.subproblems >= work.max_subproblems:
        raise OverflowError("subproblem limit")
    work.subproblems += 1
    n = len(gains)
    s, t = n, n + 1
    adj = [[] for _ in range(n + 2)]
    hard = 1 + sum(map(abs, gains))

    def add(a, b, cap):
        i, j = len(adj[a]), len(adj[b])
        adj[a].append([b, cap, j])
        adj[b].append([a, 0, i])

    def require(v):
        if v > 0:
            add(s, v - 1, hard)
        else:
            add(-v - 1, t, hard)

    for i, gain in enumerate(gains):
        if gain > 0:
            add(s, i, gain)
        elif gain < 0:
            add(i, t, -gain)
        if on & (1 << i):
            require(i + 1)
        if off & (1 << i):
            require(-i - 1)

    pending = []
    for clause in rules:
        if any(_bit(v) & (on if v > 0 else off) for v in clause):
            continue
        rest = tuple(v for v in clause if not _bit(v) & (on | off))
        if not rest:
            return None
        if len(rest) == 1:
            require(rest[0])
        elif len(rest) == 2 and rest[0] < 0 < rest[1]:
            add(-rest[0] - 1, rest[1] - 1, hard)
        else:
            pending.append(rest)

    # Iterative blocking flow. Reverse arcs never advance within one level graph.
    flow = 0
    while True:
        dist = [-1] * len(adj)
        dist[s] = 0
        queue = deque([s])
        while queue:
            a = queue.popleft()
            for b, cap, _ in adj[a]:
                work.visit()
                if cap and dist[b] < 0:
                    dist[b] = dist[a] + 1
                    queue.append(b)
        if dist[t] < 0:
            break
        pos = [0] * len(adj)
        stack = [s]
        while stack:
            a = stack[-1]
            if a == t:
                path = [(u, adj[u][pos[u]]) for u in stack[:-1]]
                amount = min(edge[1] for _, edge in path)
                flow += amount
                if flow >= hard:
                    return None
                for _, edge in path:
                    edge[1] -= amount
                    adj[edge[0]][edge[2]][1] += amount
                stack = [s]
                continue
            while pos[a] < len(adj[a]):
                work.visit()
                b, cap, _ = adj[a][pos[a]]
                if cap and dist[b] == dist[a] + 1:
                    stack.append(b)
                    break
                pos[a] += 1
            else:
                stack.pop()
                if stack:
                    pos[stack[-1]] += 1

    # Every minimum cut contains the source-reachable side, so this also
    # supplies the least integer mask at maximum gain.
    mask = sum(1 << i for i in range(n) if dist[i] >= 0)
    score = sum(max(0, g) for g in gains) - flow
    return score, mask, adj, pending


def _ties(adj, k, work):
    """Enumerate closed residual source sides, highest edit bit decided first."""
    n = len(adj) - 2
    full = (1 << n) - 1

    def spread(start, known, reverse):
        todo = [start]
        known |= 1 << start
        while todo:
            a = todo.pop()
            for b, cap, j in adj[a]:
                work.visit()
                if reverse:
                    cap = adj[b][j][1]
                if cap and not (known >> b & 1):
                    known |= 1 << b
                    todo.append(b)
        return known

    stack = [(spread(n, 0, False), spread(n + 1, 0, True))]
    result = []
    while stack and len(result) < k:
        yes, no = stack.pop()
        if yes & no:
            raise ArithmeticError("inconsistent residual cut")
        i = (full & ~(yes | no)).bit_length() - 1
        if i < 0:
            result.append(yes & full)
        else:
            stack.append((spread(i, yes, False), no))
            stack.append((yes, spread(i, no, True)))
    return result


def ranked(gains, clauses, k=1, *, on=0, off=0, work=None, reuse_ties=True):
    """Return up to k (score, mask) pairs. Bit i-1 is selected by literal i.

    Signed nonzero literals in a rule are ORed. Each rule has two or three
    distinct variables and both signs. on and off are forced bit masks.
    An empty result means infeasible. A resource stop raises OverflowError.
    """
    gains = tuple(gains)
    n = len(gains)
    if n > 10_000 or type(k) is not int or not 1 <= k <= 10:
        raise ValueError("expected at most 10000 gains and 1..10 answers")
    if any(type(g) is not int for g in gains):
        raise ValueError("integer gains required")
    if any(type(m) is not int or m < 0 or m >> n for m in (on, off)) or on & off:
        raise ValueError("inconsistent forced masks")
    rules = []
    for clause in clauses:
        c = tuple(clause)
        if (len(c) not in (2, 3)
                or any(type(v) is not int or not 1 <= abs(v) <= n for v in c)
                or len(set(map(abs, c))) != len(c) or not min(c) < 0 < max(c)):
            raise ValueError("invalid mixed clause")
        if len(rules) >= 100_000:
            raise OverflowError("clause limit")
        rules.append(tuple(sorted(c)))
    if work is None:
        work = Work()

    root = _cut(gains, rules, on, off, work)
    if root is None:
        return []
    if reuse_ties and k > 1:
        tied = _ties(root[2], k, work)
        if len(tied) == k and all(_holds(c, m) for m in tied for c in root[3]):
            work.tied += k
            return [(root[0], m) for m in tied]

    heap = []
    serial = count()

    def offer(a, b, initial=None):
        result = initial if initial is not None else _cut(gains, rules, a, b, work)
        if result is None:
            return
        score, mask, _, pending = result
        bad = next((c for c in pending if not _holds(c, mask)), None)
        split = _bit(bad[0]) if bad else 0
        heappush(heap, (-score, mask, next(serial), a, b, split))

    offer(on, off, root)
    out = []
    while heap:
        loss, mask, _, a, b, split = heappop(heap)
        if split:
            work.rejected += 1
            offer(a | split, b)
            offer(a, b | split)
            continue
        out.append((-loss, mask))
        if len(out) == k:
            break
        # Partition all remaining solutions by first differing free bit.
        for i in range(n):
            x = 1 << i
            if x & (a | b):
                continue
            if mask & x:
                offer(a, b | x)
                a |= x
            else:
                offer(a | x, b)
                b |= x
    return out
