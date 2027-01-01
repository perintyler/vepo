from frontier import layers


def solve(n, factors, weights, origin):
    initial, graph = layers(n, factors)
    if initial != "P":
        return (0,) * n

    prefixes = [{0: 1}]
    for edges in graph:
        previous = prefixes[-1]
        current = {}
        for src, dst, chosen, local in edges:
            if local == "P" and src in previous:
                current[dst] = current.get(dst, 0) + previous[src]
        prefixes.append(current)

    selected = [0] * n
    suffix = {0: 1}
    for bit in range(n - 1, -1, -1):
        previous = {}
        for src, dst, chosen, local in graph[bit]:
            if local == "P" and dst in suffix:
                ways = suffix[dst]
                previous[src] = previous.get(src, 0) + ways
                if chosen:
                    selected[bit] += prefixes[bit].get(src, 0) * ways
        suffix = previous

    return tuple(selected)
