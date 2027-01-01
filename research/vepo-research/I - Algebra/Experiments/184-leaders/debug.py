"""Optimize pre-write guard work at the equitable synchronization bound."""
from dataclasses import dataclass

from equitable import certify
from events import _match
from progress import _bits
from syncprice import Blocks


@dataclass(frozen=True)
class Result:
    unconstrained: int
    lower: int
    leaders: tuple
    blocks: Blocks | None


def design(graph, clique, weights):
    """Try to certify an optimum by matching. A missing witness is inconclusive.
    Precondition: simple graph given by symmetric neighbor masks.
    """
    graph = tuple(graph)
    n = len(graph)
    if not 0 < clique < 1 << n or len(weights) != n or min(weights) < 0:
        raise ValueError("invalid clique or weights")
    anchors = list(_bits(clique))
    if any(clique & ~graph[i] != 1 << i for i in anchors):
        raise ValueError("expected clique")
    h = len(anchors)
    q, r = divmod(n, h)
    sizes = [q+(j < r) for j in range(h)]
    order = sorted(range(n), key=lambda i: (weights[i], i))
    position = {v: i for i, v in enumerate(order)}

    def legal(i, a):
        return i == a or (sizes[0] >= 2 and position[i] < position[a]
                          and not ((clique | graph[a]) >> i & 1))

    pairs = sorted(_match(order, anchors, legal), key=lambda x: position[x[0]])
    leaders = tuple(i for i, _ in pairs)
    raw = sum(k*weights[i] for k, i in zip(sizes, order))
    bound = sum(k*weights[i] for k, i in zip(sizes, leaders))
    failed = Result(raw, bound, leaders, None)
    groups = [(1 << i) | (1 << a) for i, a in pairs]
    used = sum(groups)
    need = [k-m.bit_count() for k, m in zip(sizes, groups)]
    if min(need) < 0:
        return failed
    remaining = [i for i in order if not used >> i & 1]
    remaining.sort(key=lambda i: -graph[i].bit_count())
    start = 0
    for depth in reversed(range(1, max(need)+1)):
        slots = [j for j, v in enumerate(need) if v >= depth]
        batch = remaining[start:start+len(slots)]
        fill = _match(batch, slots, lambda i, j: position[i] > position[leaders[j]]
                      and not graph[i] & groups[j])
        if len(fill) < len(slots):
            print(depth,len(slots),len(fill),[(i,graph[i].bit_count(),sum(not graph[i]&groups[j] for j in slots)) for i in set(batch)-{i for i,j in fill}][:6])
            return failed
        for i, j in fill:
            groups[j] |= 1 << i
        start += len(slots)
    return Result(raw, bound, leaders, certify(graph, groups))
