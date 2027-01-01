"""Compute the cost-value frontier of eligible paths through a layered graph."""


def frontier(graph, budget):
    constant_verdict, layers = graph
    if constant_verdict != "P":
        return ()

    current = {0: ((0, 0, 0),)}
    for bit, edges in enumerate(layers):
        bit_mask = 1 << bit
        candidates = {}
        for src, dst, choice, verdict, edge_cost, edge_value in edges:
            if verdict != "P" or src not in current:
                continue
            destination = candidates.setdefault(dst, {})
            for cost, value, mask in current[src]:
                total_cost = cost + edge_cost
                if total_cost > budget:
                    continue
                point = (value + edge_value, mask | (bit_mask if choice else 0))
                previous = destination.get(total_cost)
                if (
                    previous is None
                    or point[0] > previous[0]
                    or (point[0] == previous[0] and point[1] < previous[1])
                ):
                    destination[total_cost] = point

        current = {}
        for dst, by_cost in candidates.items():
            points = []
            for cost, (value, mask) in sorted(by_cost.items()):
                if not points or value > points[-1][1]:
                    points.append((cost, value, mask))
            if points:
                current[dst] = points
        if not current:
            return ()

    return tuple(current[0])
