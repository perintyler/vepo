"""Trade worst approvals against critical path using forbidden triangles."""
from typing import NamedTuple

from consider import generators, insert
from triangular import price


class Choice(NamedTuple):
    order: tuple
    height: int
    loss: int
    price: int
    edges: tuple


def optimize(down, first, budget, *, height=None, limit=1000, feasible=False):
    """Minimize (height, loss) at a message budget. Optionally stop on feasibility."""
    base = tuple(down)
    n = len(base)
    if budget < 0 or first < 0 or first >> n or any(
            first >> j & 1 and x & ~first for j, x in enumerate(base)):
        raise ValueError("need one-way cut and nonnegative budget")
    parents = [[] for _ in base]
    cross = []
    for i, j in generators(base):
        parents[j].append(i)
        if first >> i & 1 and not first >> j & 1:
            cross.append((i, j))
    sources = sorted({i for i, j in cross})
    ports = sources+sorted({j for i, j in cross})
    mask = (1 << len(sources))-1
    best = None
    seen = set()
    initial = sum(x.bit_count() for x in base)

    def visit(q, extra):
        nonlocal best
        if q in seen or feasible and best is not None:
            return
        if len(seen) >= limit:
            raise OverflowError("closures")
        seen.add(q)
        sizes = [x.bit_count() for x in q]
        loss = sum(sizes)-initial
        lengths = [0]*n
        for i, j in extra:
            parents[j].append(i)
        for j in sorted(range(n), key=sizes.__getitem__):
            lengths[j] = 1+max((lengths[i] for i in parents[j]), default=0)
        for i, j in extra:
            parents[j].pop()
        h = max(lengths, default=0)
        if height is not None and h > height:
            return
        if best is not None and (h, loss) >= (best.height, best.loss):
            return
        sub = tuple(sum(1 << k for k, i in enumerate(ports) if q[j] >> i & 1)
                    for j in ports)
        z = price(sub, mask)
        if z.worst <= budget:
            best = Choice(q, h, loss, z.worst, extra)
            return
        children = {}
        witness = z.matching[:budget+1]
        for r, (x, _) in enumerate(witness):
            for _, y in witness[:r]:
                for a, b in cross:
                    jumps = tuple((i, j) for i, j in ((ports[x], a), (b, ports[y]))
                                  if not q[j] >> i & 1)
                    child = insert(q, jumps)
                    if child is not None:
                        children[child] = jumps
        for child in sorted(children, key=lambda t: sum(v.bit_count() for v in t)):
            visit(child, extra+children[child])
            if feasible and best is not None:
                return

    try:
        visit(base, ())
    except OverflowError:
        return best, len(seen), False
    return best, len(seen), True
