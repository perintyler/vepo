"""Split off independent jobs and price the residual graph exactly."""
from functools import lru_cache

from progress import _bits


def separate(graph):
    n = len(graph)
    for i, x in enumerate(graph):
        if x < 0 or x >> n or x >> i & 1 or any(not graph[j] >> i & 1 for j in _bits(x)):
            raise ValueError("expected simple undirected graph")
    full = (1 << n)-1
    return sum(1 << i for i, g in enumerate(graph) if g == (full ^ (1 << i)))


def allocate(graph, bits, reserved, budget=100000):
    """Heuristic relocation. None does not imply infeasibility."""
    if bits < 1 or not reserved or any(not 0 <= k <= bits for k in reserved):
        raise ValueError("invalid capacity")
    universal = separate(graph)
    if universal.bit_count() != sum(reserved):
        raise ValueError("wrong number of independent jobs")

    @lru_cache(50000)
    def count(s):
        if not s:
            return 1
        bit = s & -s
        return count(s ^ bit)+count(s & graph[bit.bit_length()-1])

    groups = [((1 << len(graph))-1) ^ universal]+[0]*(len(reserved)-1)
    scales = [1 << (2*k) for k in reserved]
    while True:
        prices = [count(g) for g in groups]
        if all(x << r <= 1 << bits for x, r in zip(prices, reserved)):
            points = iter(_bits(universal))
            return tuple(g | sum(1 << next(points) for _ in range(r))
                         for g, r in zip(groups, reserved))
        best = (0,)
        for j, group in enumerate(groups):
            for i in _bits(group):
                old = ((prices[j]-count(graph[i] & group))**2-prices[j]**2)*scales[j]
                for k, other in enumerate(groups):
                    if j == k:
                        continue
                    budget -= 1
                    if budget < 0:
                        raise OverflowError("relocation budget")
                    new = ((prices[k]+count(graph[i] & other))**2-prices[k]**2)*scales[k]
                    best = min(best, (old+new, i, j, k))
        if best == (0,):
            return None
        _, i, j, k = best
        groups[j] ^= 1 << i
        groups[k] |= 1 << i


def packing(graph, colors):
    """Lower bound on total states by edge-disjoint cliques in the residual graph."""
    if colors < 1:
        raise ValueError("expected positive colors")
    remove = separate(graph)
    remaining = [0 if remove >> i & 1 else x & ~remove for i, x in enumerate(graph)]
    total = len(graph)-remove.bit_count()+colors
    witness = []
    while max(map(int.bit_count, remaining), default=0) >= colors:
        v = max(range(len(graph)), key=lambda i: remaining[i].bit_count())
        clique = 1 << v
        more = remaining[v]
        while more:
            j = max(_bits(more), key=lambda i: (remaining[i] & more).bit_count())
            clique |= 1 << j
            more &= remaining[j]
        for i in _bits(clique):
            remaining[i] &= ~clique
        q, r = divmod(clique.bit_count(), colors)
        if clique.bit_count() > colors:
            total += ((colors+r) << q)-colors-clique.bit_count()
            witness.append(clique)
    return total, tuple(witness)
