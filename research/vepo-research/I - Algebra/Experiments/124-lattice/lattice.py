"""Largest Cartesian families of optimal checkpoint schedules via two cuts."""

from bisect import bisect_left
from collections import Counter, defaultdict, deque
from dataclasses import dataclass
from math import prod


def _reachable(arcs, root):
    graph = defaultdict(list)
    for a, b in arcs:
        graph[a].append(b)
    seen = {root}
    stack = [root]
    while stack:
        for v in graph[stack.pop()]:
            if v not in seen:
                seen.add(v)
                stack.append(v)
    return seen


def _cut(required, reward, penalty=()):
    # A threshold is true on the source side. Terminals are True and False.
    graph = defaultdict(lambda: defaultdict(int))

    def add(a, b, c):
        if a != b and c > 0:
            graph[a][b] += c
            graph[b][a] += 0

    finite = 0
    for node, w in reward.items():
        add(True, node, w)
        add(node, False, -w)
        finite += abs(w)
    for a, b, w in penalty:
        add(a, b, w)
        finite += w
    for a, b in required:
        add(a, b, finite + 1)
    while True:
        queue = deque([True])
        prev = {True: None}
        while queue and False not in prev:
            a = queue.popleft()
            for b, c in graph[a].items():
                if c > 0 and b not in prev:
                    prev[b] = a
                    queue.append(b)
        if False not in prev:
            break
        path = []
        b = False
        while b is not True:
            a = prev[b]
            path.append((a, b))
            b = a
        delta = min(graph[a][b] for a, b in path)
        for a, b in path:
            graph[a][b] -= delta
            graph[b][a] += delta
    if any(a in prev and b not in prev for a, b in required):
        return None
    return tuple((a, b) for a in graph for b, c in graph[a].items() if c)


def _log_sizes(sizes):
    # Scores are additive over prime factors, including exact product ties.
    m = max(sizes, default=1)
    q = 64 * (1 + sum(sizes))**3 * prod(sizes)
    terms = q.bit_length()
    score = [0] * (m + 1)
    approx = 0
    for k in range(1, m):
        power = base = 2*k + 1
        partial = 0
        for j in range(terms):
            partial += (2*q*terms) // ((2*j+1)*power)
            power *= base*base
        approx += partial // terms
        n = k+1
        divisor = next((d for d in range(2, n) if n % d == 0), None)
        score[n] = approx if divisor is None else score[divisor] + score[n//divisor]
    return score


def _literal(i, k, sizes):
    if k <= 0:
        return True
    if k >= sizes[i]:
        return False
    return i, k


def _truth(node, labels):
    return node if type(node) is bool else labels[node[0]] >= node[1]


@dataclass(frozen=True)
class Lattice:
    cost: int
    volume: int
    least: tuple
    greatest: tuple
    domains: tuple
    optimal_rules: tuple
    menu_rules: tuple

    def optimal(self, labels):
        return (len(labels) == len(self.domains)
                and all(x in d for x, d in zip(labels, self.domains))
                and all(not _truth(a, labels) or _truth(b, labels)
                        for a, b in self.optimal_rules))

    def maximum(self, menus):
        """Menus must be supplied as increasing sequences without duplicates."""
        if len(menus) != len(self.domains):
            return False
        endpoints = []
        for row, d in zip(menus, self.domains):
            row = tuple(row)
            if not row or row[0] not in d:
                return False
            start = d.index(row[0])
            if d[start:start+len(row)] != row:
                return False
            endpoints.extend((start, start+len(row)-1))
        return all(not _truth(a, endpoints) or _truth(b, endpoints)
                   for a, b in self.menu_rules)


def checkpoint(costs, implications):
    """Minimize additive prices under (i,a,j,b): phase[i]>=a implies phase[j]>=b.

    Each job has its own nonempty integer cost sequence, indexed from zero.
    Thresholds zero and len(row) mean always and never, respectively.
    Return None for infeasibility.
    """
    rows = tuple(map(tuple, costs))
    sizes = tuple(map(len, rows))
    if any(not row or any(type(c) is not int for c in row) for row in rows):
        raise ValueError("expected nonempty integer costs")
    required, reward = [], Counter()
    for i, row in enumerate(rows):
        for k in range(1, len(row)):
            reward[i, k] = row[k-1] - row[k]
            if k > 1:
                required.append(((i, k), (i, k-1)))
    for i, a, j, b in implications:
        for job, t in ((i, a), (j, b)):
            if (type(job) is not int or not 0 <= job < len(rows)
                    or type(t) is not int or not 0 <= t <= sizes[job]):
                raise ValueError("invalid threshold")
        required.append((_literal(i, a, sizes), _literal(j, b, sizes)))
    optimal = _cut(required, reward)
    if optimal is None:
        return None
    low = _reachable(optimal, True)
    high = _reachable(((b, a) for a, b in optimal), False)
    # Absorb forced nodes and same-job rules into the local phase catalogs.
    def simplify(a):
        return True if a in low else False if a in high else a
    graph = defaultdict(list)
    for a, b in optimal:
        graph[a].append(b)

    def supported(i, phase):
        # A phase pins threshold p to true and p+1 to false.
        start = _literal(i, phase, sizes)
        end = _literal(i, phase+1, sizes)
        if start in high or end in low:
            return False
        if start in low or end in high:
            return True
        stack, seen = [start], {start}
        while stack:
            for z in graph[stack.pop()]:
                if z == end:
                    return False
                if z not in seen:
                    seen.add(z)
                    stack.append(z)
        return True

    domains = [[x for x in range(n) if supported(i, x)] for i, n in enumerate(sizes)]
    cross = []
    for a, b in optimal:
        a, b = simplify(a), simplify(b)
        if a is False or b is True:
            continue
        i, p = a
        j, r = b
        if i == j:
            domains[i] = [x for x in domains[i] if x < p or x >= r]
        else:
            cross.append((i, p, j, r))
    domains = tuple(map(tuple, domains))
    lens = tuple(map(len, domains))
    dims = tuple(n for n in lens for _ in range(2))
    score = _log_sizes(lens)
    required, reward, penalty = [], Counter(), []
    for i, n in enumerate(lens):
        for p in range(1, n):
            a, b = (2*i, p), (2*i+1, p)
            required.append((a, b))
            if p > 1:
                required.extend([(a, (2*i, p-1)), (b, (2*i+1, p-1))])
            reward[a] -= score[2]
            reward[b] += score[p+1] - score[p]
            for r in range(p+1, n):
                d = r-p
                weight = 2*score[d+1] - score[d] - score[d+2]
                if weight < 0:
                    raise AssertionError("lost discrete concavity")
                reward[a] += weight
                penalty.append((a, (2*i+1, r), weight))
    for i, p, j, r in cross:
        required.append((_literal(2*i+1, bisect_left(domains[i], p), dims),
                         _literal(2*j, bisect_left(domains[j], r), dims)))
    menus = _cut(required, reward, penalty)
    if menus is None:
        raise AssertionError("singleton optimum lost")

    def decode(source, invert):
        endpoints = [sum(((i, k) in source) != invert for k in range(1, n))
                     for i, n in enumerate(dims)]
        return tuple(d[endpoints[2*i]:endpoints[2*i+1]+1] for i, d in enumerate(domains))

    least = decode(_reachable(menus, True), False)
    greatest = decode(_reachable(((b, a) for a, b in menus), False), True)
    price = sum(row[menu[0]] for row, menu in zip(rows, least))
    return Lattice(price, prod(map(len, least)), least, greatest, domains, optimal, menus)
