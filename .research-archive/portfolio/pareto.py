def frontier(graph, budget, *, permutation=None):
    """Keep only the affordable Pareto frontier at each reachable state."""
    constant, layers = graph
    if constant != "P":
        return ()

    prefixes = {0: ((0, 0, 0),)}
    for bit, layer in enumerate(layers):
        candidates = {}
        for src, dst, choice, verdict, charge, reward in layer:
            if verdict != "P" or src not in prefixes:
                continue
            by_cost = candidates.setdefault(dst, {})
            original = bit if permutation is None else permutation[bit]
            choice_mask = choice << original
            for prefix_cost, prefix_value, prefix_mask in prefixes[src]:
                cost = prefix_cost + charge
                if cost > budget:
                    continue
                value = prefix_value + reward
                mask = prefix_mask | choice_mask
                previous = by_cost.get(cost)
                if (previous is None or value > previous[0]
                        or (value == previous[0] and mask < previous[1])):
                    by_cost[cost] = value, mask

        prefixes = {}
        for dst, by_cost in candidates.items():
            best = None
            points = []
            for cost, (value, mask) in sorted(by_cost.items()):
                if best is None or value > best:
                    points.append((cost, value, mask))
                    best = value
            if points:
                prefixes[dst] = tuple(points)
        if not prefixes:
            return ()

    return prefixes.get(0, ())
