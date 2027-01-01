from frontier import layers


def solve(n, factors, weights, origin):
    initial, graph = layers(n, factors)
    severity = {"P": 0, "U": 1, "F": 2}
    initial_counts = [0, 0, 0]
    initial_counts[severity[initial]] = 1
    counts = {0: initial_counts}

    for edges in graph:
        next_counts = {}
        for src, dst, chosen, local in edges:
            edge_severity = severity[local]
            target = next_counts.setdefault(dst, [0, 0, 0])
            for prior_severity, ways in enumerate(counts[src]):
                target[max(edge_severity, prior_severity)] += ways
        counts = next_counts

    return tuple(counts[0])
