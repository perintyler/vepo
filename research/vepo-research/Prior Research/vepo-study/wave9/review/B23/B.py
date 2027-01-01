def _prune(rows):
    """Keep the Pareto frontier, preferring the smallest mask at equal points."""
    best_at_cost = {}
    for cost, value, mask in rows:
        old = best_at_cost.get(cost)
        if old is None or value > old[0] or (value == old[0] and mask < old[1]):
            best_at_cost[cost] = (value, mask)
    kept = []
    best_value = None
    for cost in sorted(best_at_cost):
        value, mask = best_at_cost[cost]
        if best_value is None or value > best_value:
            kept.append((cost, value, mask))
            best_value = value
    return kept


def frontier(graph, budget):
    constant, layers = graph
    if constant != 'P':
        return ()
    states = {0: [(0, 0, 0)]}
    for bit_index, layer in enumerate(layers):
        candidates = {}
        for src, dst, choice, verdict, edge_cost, edge_value in layer:
            if verdict != 'P':
                continue
            bit = 1 << bit_index if choice else 0
            for cost, value, mask in states.get(src, ()):
                nc = cost + edge_cost
                if nc <= budget:
                    candidates.setdefault(dst, []).append(
                        (nc, value + edge_value, mask | bit))
        states = {state: _prune(rows) for state, rows in candidates.items()}
    return tuple(states.get(0, ()))
