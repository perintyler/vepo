"""Certified lower bounds for independent-register capacities."""
from functools import lru_cache
from itertools import product

from isolates import separate
from progress import _bits


def skeleton(graph, width):
    """Return (vertex, parents) in elimination order for a partial width-w graph."""
    separate(graph)
    if width < 0:
        raise ValueError("negative width")
    a = list(graph)
    order = []
    fill = {}
    live = set(range(len(a)))
    while live:
        i = min(live, key=lambda j: (a[j].bit_count(), j))
        order.append(i)
        fill[i] = a[i]
        for j in _bits(a[i]):
            a[j] = (a[j] | a[i]) & ~((1 << i) | (1 << j))
        live.remove(i)
    bags = [0]
    result = []
    for i in reversed(order):
        more = max((bag & fill[i] for bag in bags),
                   key=lambda t: ((t & graph[i]).bit_count(), t.bit_count()))
        if more.bit_count() > width:
            j = min(_bits(more), key=lambda j: (graph[i] >> j & 1, (graph[j] & more).bit_count(),
                                                graph[j].bit_count()))
            more ^= 1 << j
        result.append((i, more))
        bags.append(more | (1 << i))
    return tuple(reversed(result))


def collapse(graph):
    """Compress mutually nonadjacent twins for a scalar objective."""
    separate(graph)
    classes = {}
    for i, x in enumerate(graph):
        classes.setdefault(x, []).append(i)
    reps = [v[0] for v in classes.values()]
    return (tuple(sum(1 << j for j, v in enumerate(reps) if x >> v & 1)
                  for x in classes), tuple(map(len, classes.values())))


def floor(graph, weights, width, budget=2000000):
    """Lower bound on weighted total states, including an empty clique per color."""
    if not weights or min(weights) < 0:
        raise ValueError("need nonnegative weights")
    graph, mult = collapse(graph)
    steps = skeleton(graph, width)
    parents = dict(steps)
    position = {v: i for i, (v, _) in enumerate(steps)}
    graph2 = [0]*len(graph)
    for i, s in steps:
        s &= graph[i]
        graph2[i] |= s
        for j in _bits(s):
            graph2[j] |= 1 << i

    @lru_cache(50000)
    def count(s):
        if not s:
            return 1
        b = s & -s
        j = b.bit_length()-1
        return count(s ^ b)+mult[j]*count(s & graph2[j])

    k = len(weights)
    inbox = [[] for _ in graph]
    bound = sum(weights)
    rows = 0
    for i, s in steps:
        vs = tuple(sorted(_bits(s), key=position.get))
        rows += k**len(vs)
        if rows > budget:
            raise OverflowError("separator budget")
        masks = [1 << v for v in vs]
        table = {}
        for labels in product(range(k), repeat=len(vs)):
            groups = [0]*k
            for c, b in zip(labels, masks):
                groups[c] |= b
            values = [w*mult[i]*count(g & graph2[i]) for w, g in zip(weights, groups)]
            for indices, child in inbox[i]:
                costs = child[tuple(labels[j] for j in indices)]
                for c, x in enumerate(costs):
                    values[c] += x
            if vs:
                table.setdefault(labels[1:], []).append(min(values))
            else:
                bound += min(values)
        inbox[i].clear()
        if vs:
            v = vs[0]
            assert not s & ~(parents[v] | (1 << v))
            context = tuple(sorted(_bits(parents[v]), key=position.get))
            inbox[v].append((tuple(context.index(j) for j in vs[1:]), table))
    return bound, rows
