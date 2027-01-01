"""One triangular witness valid at every refinement within a height cap."""
from functools import lru_cache
from typing import NamedTuple

from consider import generators
from maxport import projection


class Certificate(NamedTuple):
    pairs: tuple
    checks: int
    moves: int


def find(down, first, height, limit=100000):
    ports, edges, d = projection(down, first)
    if d[-2][-1] > height:
        raise ValueError("infeasible starting height")
    checks = moves = 0

    def possible(x, y):
        nonlocal checks
        if d[x][y] >= 0:
            return True
        for a, b in edges:
            checks += 1
            if checks > limit:
                raise OverflowError("bridges")
            left = d[x][a] < 0
            right = d[b][y] < 0
            if left and (d[a][x] >= 0 or d[-2][x]+1+d[a][-1] > height):
                continue
            if right and (d[y][b] >= 0 or d[-2][b]+1+d[y][-1] > height):
                continue
            if left and right and d[-2][x]+2+d[a][b]+d[y][-1] > height:
                continue
            return True
        return False

    forbidden = {y: sum(1 << x for x in {i for i, j in edges} if possible(x, y))
                 for y in {j for i, j in edges}}

    @lru_cache(None)
    def longest(used):
        nonlocal moves
        best = ()
        for x, y in edges:
            moves += 1
            if moves > limit:
                raise OverflowError("unions")
            if not used >> x & 1:
                trial = ((ports[x], ports[y]),)+longest(used | forbidden[y])
                if len(trial) > len(best):
                    best = trial
        return best

    return Certificate(longest(0), checks, moves)


def verify(down, first, height, witness):
    """Full-graph check by topological peeling. Requires feasible original height."""
    n = len(down)
    arcs = generators(tuple(down))
    bridges = [(a, b) for a, b in arcs if first >> a & 1 and not first >> b & 1]
    if type(witness) is not tuple or not witness:
        return False
    if any(type(e) is not tuple or len(e) != 2 or any(type(i) is not int for i in e)
           or e not in bridges for e in witness):
        return False
    degree = [0]*n
    succ = [[] for _ in down]
    for a, b in arcs:
        degree[b] += 1
        succ[a].append(b)

    def feasible(x, a, b, y):
        left = degree.copy()
        more = {}
        for i, j in ((x, a), (b, y)):
            if i != j:
                more[i] = j
                left[j] += 1
        queue = [i for i in range(n) if not left[i]]
        count = 0
        for _ in range(height):
            if not queue:
                break
            count += len(queue)
            new = []
            for i in queue:
                for j in (succ[i]+[more[i]] if i in more else succ[i]):
                    left[j] -= 1
                    if not left[j]:
                        new.append(j)
            queue = new
        return count == n

    return not any(feasible(x, a, b, y) for h, (x, _) in enumerate(witness)
                   for _, y in witness[:h] for a, b in bridges)
