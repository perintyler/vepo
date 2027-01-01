from frontier import layers


def solve(n, factors, weights, origin):
    initial, graph = layers(n, factors)
    severity = {"P": 0, "U": 1, "F": 2}
    initial_counts = [0, 0, 0]
    initial_counts[severity[initial]] = 1
    counts = {0: initial_counts}

    for layer in graph:
        next_counts = {}
        for src, dst, _, local in layer:
            destination = next_counts.setdefault(dst, [0, 0, 0])
            local_severity = severity[local]
            for previous_severity, count in enumerate(counts[src]):
                destination[max(previous_severity, local_severity)] += count
        counts = next_counts

    return tuple(counts[0])
