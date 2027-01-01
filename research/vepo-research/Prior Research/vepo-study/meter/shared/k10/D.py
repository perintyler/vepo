from frontier import layers


def solve(n, factors, weights, origin):
    initial, graph = layers(n, factors)
    if initial != "P":
        return (0,) * n

    # Store the passing suffix counts at the cut following each layer.
    suffix_counts = [None] * n
    suffix = {0: 1}
    for i in range(n - 1, -1, -1):
        suffix_counts[i] = suffix
        previous = {}
        for src, dst, _, local in graph[i]:
            if local == "P" and dst in suffix:
                previous[src] = previous.get(src, 0) + suffix[dst]
        suffix = previous

    prefix = {0: 1}
    selected = []
    for layer, suffix in zip(graph, suffix_counts):
        following = {}
        count = 0
        for src, dst, chosen, local in layer:
            if local == "P" and src in prefix:
                paths = prefix[src]
                following[dst] = following.get(dst, 0) + paths
                if chosen:
                    count += paths * suffix.get(dst, 0)
        selected.append(count)
        prefix = following
    return tuple(selected)
