"""Buy equality or relative measurements for a graph of required comparisons."""

from collections import Counter, defaultdict
from dataclasses import dataclass
from heapq import heapify, heappop, heappush

from reprice import _Forest, _intersect


def _balanced(block, ext):
    # Allocate the |block|-2 appearances of a Prüfer sequence.
    queue = [(ext[i] + 1, i) for i in block]
    heapify(queue)
    code = []
    for _ in range(len(block) - 2):
        d, i = heappop(queue)
        code.append(i)
        heappush(queue, (d + 1, i))
    count = Counter(code)
    leaves = [i for i in block if not count[i]]
    heapify(leaves)
    for i in code:
        yield heappop(leaves), i
        count[i] -= 1
        if not count[i]:
            heappush(leaves, i)
    yield tuple(leaves)


@dataclass(frozen=True)
class Plan:
    demands: tuple
    strong: tuple
    weak: tuple
    forests: tuple
    price: int

    @property
    def cost(self):
        return self.price * len(self.strong) + len(self.weak)

    def certified(self):
        # A disjoint packing supplies a lower bound for every component plan.
        edges = {e for tree in self.forests for e in tree}
        if (len(self.forests) > self.price or len(edges) != self.cost
                or len(edges) != sum(map(len, self.forests))
                or not edges <= set(self.demands)):
            return False
        for tree in self.forests:
            forest = _Forest()
            if any(not forest.add(a, b, 0) for a, b in tree):
                return False
        signed = _Forest()
        for a, b in self.strong:
            signed.add(a, b, 0)
        remaining = set(self.weak)
        return all((a, b) in remaining or signed.root(a) == signed.root(b)
                   for a, b in self.demands)

    def evaluate(self, equal, difference):
        """difference(a,b) supplies value[b] minus value[a] on unbounded integers."""
        adj = defaultdict(list)
        for a, b in self.strong:
            delta = difference(a, b)
            adj[a].append((b, delta))
            adj[b].append((a, -delta))
        value = {}
        for start in adj:
            if start in value:
                continue
            value[start] = 0
            stack = [start]
            while stack:
                i = stack.pop()
                for j, d in adj[i]:
                    if j not in value:
                        value[j] = value[i] + d
                        stack.append(j)
        out = {(a, b): equal(a, b) for a, b in self.weak}
        for a, b in self.demands:
            if (a, b) not in out:
                out[a, b] = value[a] == value[b]
        return out


def plan(pairs, price, *, balance=False):
    """Return a minimum-cost plan and a matching packing of forests.

    Positions are nonnegative integer IDs. Results use normalized pairs.
    Self-pairs are omitted. balance minimizes unweighted peak incidence
    within the finest cost-optimal partition.
    """
    if type(price) is not int or price < 1:
        raise ValueError("expected a positive integer price")
    demand = set()
    for a, b in pairs:
        if type(a) is not int or type(b) is not int or min(a, b) < 0:
            raise ValueError("invalid positions")
        if a != b:
            demand.add((min(a, b), max(a, b)))
    edges = tuple(sorted(demand))
    if not edges:
        return Plan((), (), (), (), price)
    vertices = sorted({i for e in edges for i in e})
    ids = {v: j for j, v in enumerate(vertices)}
    k = min(price, len(vertices))
    left, right = {}, {}
    for j, (a, b) in enumerate(edges):
        for c in range(k):
            left[j, c] = (2*j, 2*j + 1, 0)
            offset = c * len(vertices)
            right[j, c] = (offset + ids[a], offset + ids[b], 0)
    chosen, cut = _intersect(left, right, (set(), set()))
    packing = [[] for _ in range(k)]
    for j, c in sorted(chosen):
        packing[c].append(edges[j])
    components = _Forest()
    for j, c in sorted(cut):
        components.add(*edges[j], 0)
    blocks = defaultdict(list)
    for i in vertices:
        blocks[components.root(i)].append(i)
    weak = tuple((a, b) for a, b in edges if components.root(a) != components.root(b))
    degree = Counter(i for e in weak for i in e)
    strong = []
    for block in blocks.values():
        if len(block) >= 2:
            strong.extend(_balanced(block, degree) if balance else zip(block, block[1:]))
    result = Plan(edges, tuple(strong), weak, tuple(map(tuple, packing)), price)
    if not result.certified():
        raise ValueError("invalid forest certificate")
    return result


def spans(blocks, strong, weak):
    """Can these measurements decide simultaneous block constancy on integers?

    blocks[i] is the block label of position i. Probe inputs use valid indices.
    """
    connected = _Forest()
    for a, b in strong:
        connected.add(a, b, 0)
    for a, b in weak:
        if blocks[a] == blocks[b]:
            connected.add(a, b, 0)
    component = {}
    for i, label in enumerate(blocks):
        root = connected.root(i)
        if component.setdefault(label, root) != root:
            return False
    return True
