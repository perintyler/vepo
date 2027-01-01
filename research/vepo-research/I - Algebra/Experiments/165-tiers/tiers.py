"""Parallel strict relocations via ordered partitions of guarded roots."""
from collections import Counter
from dataclasses import dataclass
from itertools import product

from eight import independent
from guards import Guard, Leaf, Original, compile_edits, delete, move, prefixes, put
from realize import _parking, validate
from rounds import Schedule


@dataclass(frozen=True)
class Estimate:
    cost: int
    levels: tuple
    schedule: Schedule


def transport(plan):
    live = validate(plan)
    roots = set(plan.roots)
    transfers = {v.path: p for p, v in plan.outputs if isinstance(v, Original)}
    if len(live) != len(plan.inputs) or len(live) != len(plan.outputs) or len(roots) < 2:
        raise ValueError("expected pure bijection and at least two roots")
    owners = {p: next((r for r in prefixes(p) if r in roots), None)
              for p in (*transfers, *transfers.values())}
    for row in (plan.inputs, plan.outputs):
        counts = Counter(owners[p] for p, v in row)
        if None in counts or any(counts[r] < 2 for r in roots):
            raise ValueError("need two proper endpoints of each kind per region")
    return transfers, owners


def model(roots, edges, count):
    """Minimize ordered level cost. Use imbalance at two levels."""
    index = {r: i for i, r in enumerate(roots)}
    items = [(index[x], index[y], n) for (x, y), n in edges.items()]
    if count == 2:
        balance = [0]*len(roots)
        for x, y, n in items:
            balance[x] += n
            balance[y] -= n
        levels = tuple(int(v > 0) for v in balance)
        if not any(levels):
            levels = (0,) + (1,)*(len(roots)-1)
        candidates = [levels]
    else:
        candidates = product(range(count), repeat=len(roots))

    def cost(h):
        return sum(n*(2 - (h[x] > h[y]) + (h[x] == 0 and h[y] == count-1))
                   for x, y, n in items)
    return min((cost(h), h) for h in candidates if 0 in h and count-1 in h)

def optimize(plan, deadline, scratch=Leaf(0o100644, b'temporary')):
    """Return best model cost and an explicit schedule within 3r of optimum."""
    if not isinstance(deadline, int) or deadline < 7:
        raise ValueError("integer deadline at least seven")
    transfers, owners = transport(plan)
    roots = plan.roots
    count = min(len(roots), 1+(deadline-4)//3)
    edges = Counter((owners[p], owners[q]) for p, q in transfers.items())
    cost, heights = model(roots, edges, count)
    level = dict(zip(roots, heights))
    first = _parking(plan, roots[heights.index(0)])
    last = _parking(plan, roots[heights.index(count-1)])
    rows = [[] for _ in range(3*count+1)]
    for r in roots:
        t = 3*level[r]+1
        rows[t].append(put(r, scratch, Guard.ABSENT))
        rows[t+1].append(delete(r, scratch))

    def send(i, p, q):
        rows[3*i].append(move(p, q))

    for p, q in transfers.items():
        x, y = level[owners[p]], level[owners[q]]
        if x > y:
            send(x, p, q)
        elif x:
            a = next(first)
            send(x, p, a)
            send(y+1, a, q)
        elif y < count-1:
            a = next(last)
            send(0, p, a)
            send(y+1, a, q)
        else:
            a, b = next(last), next(first)
            send(0, p, a)
            send(1, a, b)
            send(count, b, q)
    layers = tuple(tuple(row) for row in rows if row)
    work = sum(map(len, layers))
    if work != cost+2*len(roots) or not all(map(independent, layers)):
        raise AssertionError("invalid schedule")
    if compile_edits(a for layer in layers for a in layer) != plan:
        raise AssertionError("non-equivalent schedule")
    return Estimate(cost, heights, Schedule(work, layers))

