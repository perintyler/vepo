from frontier import layers


def solve(n, factors, weights, origin):
    initial, graph = layers(n, factors)
    if initial != "P":
        return (None,) * n

    prefixes = [{0: 0}]
    for weight, edges in zip(weights, graph):
        previous = prefixes[-1]
        current = {}
        for src, dst, chosen, local in edges:
            if local != "P" or src not in previous:
                continue
            utility = previous[src] + chosen * weight
            if dst not in current or utility > current[dst]:
                current[dst] = utility
        prefixes.append(current)

    result = [None] * n
    suffix = {0: 0}
    for bit in range(n - 1, -1, -1):
        opposite = 1 - ((origin >> bit) & 1)
        previous = {}
        for src, dst, chosen, local in graph[bit]:
            if local != "P" or dst not in suffix:
                continue
            utility = chosen * weights[bit] + suffix[dst]
            if src not in previous or utility > previous[src]:
                previous[src] = utility
            if chosen == opposite and src in prefixes[bit]:
                total = prefixes[bit][src] + utility
                if result[bit] is None or total > result[bit]:
                    result[bit] = total
        suffix = previous
    return tuple(result)
