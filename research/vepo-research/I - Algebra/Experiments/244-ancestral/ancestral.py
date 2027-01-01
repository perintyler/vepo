"""Count equivalent routes and minimize replay cost in a snapshot DAG."""
from typing import NamedTuple


class Route(NamedTuple):
    count: int
    cost: int
    path: tuple


def catalog(parents, touched, cost, final, limit=100000):
    """Topological IDs, empty origin -1, target last. Integer path bit sets."""
    if final < 0:
        raise ValueError("invalid final support")
    states = {-1: {0: Route(1, 0, ())}}
    calls = 0
    for j, incoming in enumerate(parents):
        if not incoming or len(set(incoming)) != len(incoming):
            raise ValueError("missing or duplicate parent")
        table = {}
        for i in incoming:
            if i not in states or touched[i, j] < 0:
                raise ValueError("invalid edge or mask")
            extra = touched[i, j] & ~final
            for mask, (n, w, path) in states[i].items():
                calls += 1
                if calls > limit:
                    raise OverflowError("route transitions")
                key = mask | extra
                best = (w+cost[i, j], len(path)+1, path+(j,))
                if key in table:
                    old = table[key]
                    n += old.count
                    best = min(best, (old.cost, len(old.path), old.path))
                table[key] = Route(n, best[0], best[2])
        states[j] = table
    return states[len(parents)-1], calls, sum(map(len, states.values()))


def first_path(parents):
    j = len(parents)-1
    path = []
    while j != -1:
        path.append(j)
        i = parents[j][0]
        if not -1 <= i < j:
            raise ValueError("bad first parent")
        j = i
    return tuple(reversed(path))


def arcs(path):
    return zip((-1,)+path, path)
