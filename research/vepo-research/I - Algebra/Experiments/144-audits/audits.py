"""Optimal cover and independently checked packing of replay lifetimes."""

from dataclasses import dataclass
from heapq import heappop, heappush


@dataclass(frozen=True)
class Bundle:
    side: str  # 'start' or 'end' of the inclusive interval
    time: int
    members: frozenset  # indices in the lifetime array
    price: int


@dataclass(frozen=True)
class Proof:
    snapshots: tuple
    bundles: tuple
    packing: tuple
    price: int
    searches: int


def lifetimes(frames):
    """Return (first, last, key) triples in birth order."""
    rows = []
    last = {}
    for i in reversed(range(len(frames))):
        for k in dict.fromkeys(frames[i]):
            rows.append((i, last.get(k, len(frames))-1, k))
            last[k] = i
    return tuple(reversed(rows))


def _network(rows, prices, bundles):
    n = len(prices)
    if any(type(c) is not int or c < 0 for c in prices):
        raise ValueError("snapshot price")
    if any(not (type(i) is type(j) is int and 0 <= i <= j < n) for i, j, k in rows):
        raise ValueError("interval")
    edges = [(i, i+1, c) for i, c in enumerate(prices)]+[None]*len(bundles)
    tips = [[i, j+1] for i, j, k in rows]
    for t in sorted(range(len(bundles)), key=lambda t: -len(bundles[t].members)):
        b = bundles[t]
        if (not b.members or type(b.price) is not int or b.price < 0
                or b.side not in ('start', 'end') or type(b.time) is not int):
            raise ValueError("bundle")
        a = int(b.side == 'end')
        parents = set()
        for r in b.members:
            if type(r) is not int or not 0 <= r < len(rows) or rows[r][a] != b.time:
                raise ValueError("nonincident row")
            parents.add(tips[r][a])
            tips[r][a] = n+1+t
        if len(parents) != 1:
            raise ValueError("crossing bundles")
        p, v = parents.pop(), n+1+t
        edges[n+t] = (p, v, b.price) if a else (v, p, b.price)
    return edges, tips


def optimize(rows, prices, bundles=()):
    """Nonnegative integer prices. All full snapshot checks available."""
    edges, tips = _network(rows, prices, bundles)
    graph = [[] for _ in range(len(edges)+1)]
    pot = [0]*len(graph)
    searches = 0

    def add(u, v, cost, cap, back=0):
        a = [v, cost, cap, len(graph[v])]
        b = [u, -cost, back, len(graph[u])]
        graph[u].append(a)
        graph[v].append(b)
        return b

    for u, v, c in edges:
        add(u, v, 0, c)
    returns = []
    for s, t in tips:
        # Insert a return t -> s of cost -1, initially at zero flow.
        value = 0
        while (gap := 1+pot[s]-pot[t]) > 0:
            searches += 1
            dist = [gap]*len(graph)
            dist[s] = 0
            prev = {}
            heap = [(0, s)]
            while heap:
                d, u = heappop(heap)
                if d != dist[u]:
                    continue
                if u == t:
                    break
                for a in graph[u]:
                    v, cost, cap, _ = a
                    if not cap:
                        continue
                    step = d+cost+pot[u]-pot[v]
                    if step < dist[v]:
                        dist[v] = step
                        prev[v] = u, a
                        heappush(heap, (step, v))
            delta = dist[t]
            for u, d in enumerate(dist):
                pot[u] += min(d, delta)
            if delta == gap:
                break
            path = []
            u = t
            while u != s:
                u, a = prev[u]
                path.append(a)
            inc = min(a[2] for a in path)
            value += inc
            for a in path:
                a[2] -= inc
                graph[a[0]][a[3]][2] += inc
        returns.append(add(t, s, -1, sum(prices)+1-value, value))
    selected = [i for i, (u, v, _) in enumerate(edges) if pot[v] > pot[u]]
    n = len(prices)
    y = tuple(a[2] for a in returns)
    return Proof(tuple(i for i in selected if i < n),
                 tuple(i-n for i in selected if i >= n), y, sum(y), searches)


def verify(rows, prices, bundles, proof):
    """Check cover, prices and packing without solving. Assumes well-formed instance."""
    n = len(prices)
    take, local, y = set(proof.snapshots), set(proof.bundles), proof.packing
    if (not take <= set(range(n)) or not local <= set(range(len(bundles)))
            or len(y) != len(rows) or any(type(x) is not int or x < 0 for x in y)):
        return False
    if len(take) != len(proof.snapshots) or len(local) != len(proof.bundles):
        return False
    hit, diff = set(), [0]*(n+1)
    cost = sum(prices[i] for i in take)
    for k, b in enumerate(bundles):
        if sum(y[r] for r in b.members) > b.price:
            return False
        if k in local:
            cost += b.price
            hit.update(b.members)
    prefix = [0]
    for i in range(n):
        prefix.append(prefix[-1]+int(i in take))
    for r, (i, j, _) in enumerate(rows):
        if r not in hit and prefix[j+1] == prefix[i]:
            return False
        diff[i] += y[r]
        diff[j+1] -= y[r]
    use = 0
    for i, price in enumerate(prices):
        use += diff[i]
        if use > price:
            return False
    return cost == sum(y) == proof.price
