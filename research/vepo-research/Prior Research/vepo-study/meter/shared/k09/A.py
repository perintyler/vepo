from frontier import layers


def solve(n, factors, weights, origin):
    initial, graph = layers(n, factors)
    severity = {"P": 0, "U": 1, "F": 2}
    counts = {0: [0, 0, 0]}
    counts[0][severity[initial]] = 1

    for edges in graph:
        following = {}
        for src, dst, _, local in edges:
            incoming = counts[src]
            outgoing = following.setdefault(dst, [0, 0, 0])
            edge_severity = severity[local]
            for prefix_severity, paths in enumerate(incoming):
                outgoing[max(prefix_severity, edge_severity)] += paths
        counts = following
    return tuple(counts[0])
