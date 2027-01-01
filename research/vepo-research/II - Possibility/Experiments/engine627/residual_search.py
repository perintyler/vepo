"""Best-first optimization of a product of ordered, edge-valued diagrams."""

from heapq import heappop, heappush

from migration_check import require


class Infeasible(ValueError):
    """No physical assignment satisfies all hard conditions."""


def bundle(diagram, edges, start, limit=8, *, collect_constants=False):
    """Sum narrow factors to tighten the bound without expanding large joins."""
    supports = [0, 0]
    for k, lo, hi in diagram.nodes[2:]:
        bit = 1 << (k-start) if k >= start else 0
        supports.append(bit | supports[lo[0]] | supports[hi[0]])
    packets = []
    for edge in sorted(edges, key=lambda e: -supports[e[0]].bit_count()):
        mask = supports[edge[0]]
        diagram.work.charge("packet", len(packets))
        if collect_constants and not mask and packets:
            support, previous = packets[0]
            packets[0] = support, diagram.combine(previous, edge)
            continue
        choices = [((s & mask).bit_count(), -(s | mask).bit_count(), -i)
                   for i, (s, _) in enumerate(packets) if (s | mask).bit_count() <= limit]
        if not mask or not choices:
            packets.append((mask, edge))
            continue
        i = -max(choices)[-1]
        s, previous = packets[i]
        combined = diagram.combine(previous, edge)
        if not combined[0]:
            raise Infeasible()
        packets[i] = s | mask, combined
    return [edge for _, edge in packets]


def search(nodes, edges, order, start, work):
    """Charge the gap to each factor's own maximum on every chosen edge."""
    if any(not t for t, _ in edges):
        raise Infeasible()
    potential = [None, 0]
    for _, lo, hi in nodes[2:]:
        potential.append(max(potential[t] + a for t, a in (lo, hi) if t))
    upper = sum(a + potential[t] for t, a in edges)
    roots = [t for t, _ in edges if t > 1]
    work["remaining"] = len(roots)
    dist = {}
    queue = []

    def push(items, cost, bits):
        # Equal nodes can come from separate factors. Multiplicity matters.
        state = tuple(sorted(items, key=lambda t: (nodes[t][0], t)))
        if state in dist and dist[state] <= cost:
            return
        work.charge("push", 1, 200000)
        work.charge("cells", len(state), 2000000)
        dist[state] = cost
        level = nodes[state[0]][0] if state else len(order)+1
        heappush(queue, (cost, -level, state, bits))

    push(roots, 0, 0)
    while queue:
        cost, negative_level, state, bits = heappop(queue)
        if dist[state] != cost:
            continue
        if not state:
            x = {order[j-1]: bool(bits >> (j-start) & 1) for j in range(start, len(order)+1)}
            return upper-cost, x
        work.charge("expanded", 1)
        k = -negative_level
        require(start <= k <= len(order))
        for value in (0, 1):
            children = []
            loss = 0
            i = 0
            while i < len(state) and nodes[state[i]][0] == k:
                t = state[i]
                child, offset = nodes[t][value+1]
                if not child:
                    break
                loss += potential[t] - (offset + potential[child])
                if child > 1:
                    children.append(child)
                i += 1
            else:
                require(loss >= 0)
                work.charge("moves", len(state))
                children.extend(state[i:])
                push(children, cost+loss, bits | (value << (k-start)))
    raise Infeasible()
