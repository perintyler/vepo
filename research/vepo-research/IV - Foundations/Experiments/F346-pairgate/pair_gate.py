"""Sparse empirical optimizer for a gate requiring two active checks. See PAIR_GATE.md."""

from dataclasses import dataclass
from fractions import Fraction


@dataclass(frozen=True)
class Inspection:
    order: tuple[int, ...]
    parent: tuple[int | None, ...]
    risk: Fraction
    fixed_index: int
    fixed_risk: Fraction


def _spanning_tree(adj, edges):
    # Each unvisited scan either discovers a vertex or passes a positive edge.
    n = len(adj)
    tree = [[] for _ in adj]
    component = list(range(n))
    marked = [-1] * n
    unseen = list(range(n))
    while unseen:
        leader = unseen.pop()
        queue = [leader]
        for i in queue:
            for j in adj[i]:
                marked[j] = i
            remaining = []
            for j in unseen:
                if marked[j] == i:
                    remaining.append(j)
                else:
                    component[j] = leader
                    tree[i].append(j)
                    tree[j].append(i)
                    queue.append(j)
            unseen = remaining

    # Kruskal on the remaining positive edges after zero-edge contraction.
    def find(i):
        while component[i] != i:
            component[i] = component[component[i]]
            i = component[i]
        return i

    size = [0] * n
    for i in component:
        size[i] += 1
    cost = 0
    for weight, i, j in sorted(edges):
        a, b = find(i), find(j)
        if a == b:
            continue
        if size[b] > size[a]:
            a, b = b, a
        component[b] = a
        size[a] += size[b]
        cost += weight
        tree[i].append(j)
        tree[j].append(i)
    return tree, cost


def optimize(width, counts):
    """Minimize unresolved mass after width−1 checks on complete weighted rows."""
    if type(width) is not int or not 2 <= width <= 4096:
        raise ValueError("expected width in 2..4096")
    if type(counts) is not tuple or not 1 <= len(counts) <= 65536:
        raise ValueError("expected 1..65536 complete row counts")
    total = 0
    singleton = [0] * width
    pairs = {}
    for row in counts:
        if type(row) is not tuple or len(row) != 2:
            raise ValueError("expected (active mask, count)")
        active, count = row
        if type(active) is not int or not 0 <= active < 1 << width:
            raise ValueError("expected an active mask of the stated width")
        if type(count) is not int or not 1 <= count < 2**63:
            raise ValueError("expected a positive 63-bit count")
        total += count
        if active.bit_count() == 1:
            singleton[active.bit_length() - 1] += count
        elif active.bit_count() == 2:
            i = (active & -active).bit_length() - 1
            j = active.bit_length() - 1
            pairs[i, j] = pairs.get((i, j), 0) + count

    adj = [[] for _ in singleton]
    incident = [0] * width
    for (i, j), weight in pairs.items():
        adj[i].append(j)
        adj[j].append(i)
        incident[i] += weight
        incident[j] += weight
    tree, cost = _spanning_tree(adj, ((w, i, j) for (i, j), w in pairs.items()))

    root = max(range(width), key=singleton.__getitem__)
    parent = [None] * width
    queue = [root]
    for i in queue:
        for j in tree[i]:
            if j != parent[i]:
                parent[j] = i
                queue.append(j)
    order = tuple(reversed(queue))
    fixed = min(range(width), key=lambda i: incident[i] - singleton[i])
    base = sum(singleton)
    return Inspection(order, tuple(parent), Fraction(base - singleton[root] + cost, total),
                      fixed, Fraction(base - singleton[fixed] + incident[fixed], total))
