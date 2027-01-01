def frontier(graph, budget):
    constant_verdict, layers = graph
    if constant_verdict != "P":
        return ()

    prefixes = {0: ((0, 0, 0),)}
    for bit, edges in enumerate(layers):
        selected_bit = 1 << bit
        candidates = {}
        for src, dst, choice, verdict, edge_cost, edge_value in edges:
            if verdict != "P" or src not in prefixes:
                continue
            by_cost = candidates.setdefault(dst, {})
            mask_bit = selected_bit if choice else 0
            for cost, value, mask in prefixes[src]:
                new_cost = cost + edge_cost
                if new_cost > budget:
                    continue
                new_value = value + edge_value
                new_mask = mask | mask_bit
                previous = by_cost.get(new_cost)
                if previous is None or new_value > previous[0] or (
                    new_value == previous[0] and new_mask < previous[1]
                ):
                    by_cost[new_cost] = (new_value, new_mask)

        prefixes = {}
        for dst, by_cost in candidates.items():
            points = []
            for cost in sorted(by_cost):
                value, mask = by_cost[cost]
                if not points or value > points[-1][1]:
                    points.append((cost, value, mask))
            if points:
                prefixes[dst] = tuple(points)
        if not prefixes:
            return ()

    return prefixes.get(0, ())
