"""Price paired witnesses before acquiring evidence. See WITNESS_PLAN.md."""
from collections import deque
from dataclasses import dataclass
from heapq import heappop, heappush
from math import comb


@dataclass(frozen=True)
class Plan:
    providers: tuple[int, ...]
    row_caps: tuple[int, ...]
    price: int
    reads: int
    net: int
    upper: int
    nodes: int
    cuts: int


def _team(prices, pairs, slope, required, excluded):
    """Maximize slope times covered rows less price by an integer minimum cut."""
    size = len(prices)
    source, sink = size, size + 1
    residual = [[0] * (size + 2) for _ in range(size + 2)]
    weights = [-2 * c for c in prices]
    # For Boolean entries, twice their product is their sum minus their distance.
    for i, j in pairs:
        weights[i] += slope
        weights[j] += slope
        residual[i][j] += slope
        residual[j][i] += slope
    force = sum(map(abs, weights)) + slope * len(pairs) + 1
    for i, w in enumerate(weights):
        residual[source][i] = max(0, w) + (force if i in required else 0)
        residual[i][sink] = max(0, -w) + (force if i in excluded else 0)

    # Breadth-first augmentations. The final reachable side selects the team.
    while True:
        parent = {source: source}
        queue = deque([source])
        while queue and sink not in parent:
            i = queue.popleft()
            for j, capacity in enumerate(residual[i]):
                if capacity and j not in parent:
                    queue.append(j)
                    parent[j] = i
        if sink not in parent:
            return frozenset(i for i in range(size) if i in parent)
        path = []
        j = sink
        while j != source:
            path.append((parent[j], j))
            j = parent[j]
        amount = min(residual[i][j] for i, j in path)
        for i, j in path:
            residual[i][j] -= amount
            residual[j][i] += amount


def plan(prices, offers, *, budget=31):
    """Bound optimal net reads saved. Each row offer is None or two distinct IDs."""
    if (type(prices) is not tuple or len(prices) > 32
            or any(type(c) is not int or not 0 <= c <= 10**9 for c in prices)):
        raise ValueError("expected up to 32 nonnegative integer prices through 10**9")
    if type(offers) is not tuple or not 1 <= len(offers) <= 128:
        raise ValueError("expected 1 to 128 row offers")
    if type(budget) is not int or not 1 <= budget <= 1023:
        raise ValueError("expected a node budget from 1 through 1023")
    pairs = tuple(p for p in offers if p is not None)
    for p in pairs:
        if (type(p) is not tuple or len(p) != 2 or p[0] == p[1]
                or any(type(i) is not int or not 0 <= i < len(prices) for i in p)):
            raise ValueError("expected distinct provider indices")

    n = len(offers)
    base = comb(n, 2)
    best = price = nodes = cuts = 0
    providers = covered = ()
    pending = [(-base, 0, frozenset(), frozenset())]
    while pending and nodes < budget and -pending[0][0] > best:
        neg_bound, _, required, excluded = heappop(pending)
        nodes += 1
        bound = -neg_bound
        lo, hi = 0, n - 1
        while lo <= hi:
            a = (lo + hi) // 2
            slope = n - 1 - a
            team = _team(prices, pairs, slope, required, excluded)
            cuts += 1
            rows = tuple(i for i, p in enumerate(offers)
                         if p is not None and p[0] in team and p[1] in team)
            t = len(rows)
            cost = sum(prices[i] for i in team)
            net = base - comb(n - t, 2) - cost
            if net > best:
                best, price = net, cost
                providers, covered = tuple(sorted(team)), rows
            bound = min(bound, slope * t - cost + comb(a + 1, 2))
            if bound <= best:
                break
            if t <= a:
                hi = a - 1
            else:
                lo = a + 1

        if bound > best:
            # Split on the most frequent undecided provider. Children inherit
            # a valid bound until their own cuts are evaluated.
            available = [i for p in pairs if excluded.isdisjoint(p)
                         for i in p if i not in required]
            if available:
                j = max(available, key=available.count)
                heappush(pending, (-bound, 2 * nodes, required | {j}, excluded))
                heappush(pending, (-bound, 2 * nodes + 1, required, excluded | {j}))

    upper = max(best, -pending[0][0]) if pending else best
    return Plan(providers, covered, price, n * n - best - price, best, upper, nodes, cuts)
