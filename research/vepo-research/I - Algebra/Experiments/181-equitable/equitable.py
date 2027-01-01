"""Sharp block certificates for independent file recovery."""
from events import _match
from progress import _bits
from syncprice import Blocks


def certify(graph, groups):
    """Check a partition realizes equity with no forbidden waits."""
    n = len(graph)
    full = (1 << n)-1
    for i, neighbors in enumerate(graph):
        if (neighbors < 0 or neighbors & ~full or neighbors >> i & 1
                or any(not graph[j] >> i & 1 for j in _bits(neighbors))):
            raise ValueError("expected a simple graph")
    seen = 0
    sizes = []
    for m in groups:
        if m <= 0 or m & (~full | seen) or any(graph[i] & m for i in _bits(m)):
            raise ValueError("invalid group")
        seen |= m
        sizes.append(m.bit_count())
    if seen != full or not sizes or max(sizes)-min(sizes) > 1:
        raise ValueError("not an equitable partition")
    return Blocks(tuple(groups), sum(x*x for x in sizes))


def layered(graph, anchors, order=None):
    """One clique vertex per group, then match consecutive batches.
    None means a failed construction, not a proof of infeasibility.
    """
    graph = tuple(graph)
    n = len(graph)
    if not 0 < anchors < 1 << n:
        raise ValueError("bad anchor set")
    if any(anchors & ~graph[i] != 1 << i for i in _bits(anchors)):
        raise ValueError("expected clique")
    groups = [1 << i for i in _bits(anchors)]
    b = len(groups)
    jobs = [i for i in range(n) if not anchors >> i & 1]
    if order is None:
        jobs.sort(key=lambda i: -graph[i].bit_count())
    else:
        order = list(order)
        if sorted(order) != jobs:
            raise ValueError("expected permutation of unanchored jobs")
        jobs = order
    for start in range(0, len(jobs), b):
        batch = jobs[start:start+b]
        pairs = _match(batch, range(b), lambda i, j: not graph[i] & groups[j])
        if len(pairs) < len(batch):
            return None
        for i, j in pairs:
            groups[j] |= 1 << i
    return certify(graph, groups)
