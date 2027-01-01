from frontier import layers


def solve(n, factors, weights, origin):
    initial, graph = layers(n, factors)
    if initial != "P":
        return (0,) * n

    prefixes = [{0: 1}]
    for edges in graph:
        current = prefixes[-1]
        following = {}
        for src, dst, _, local in edges:
            if local == "P" and src in current:
                following[dst] = following.get(dst, 0) + current[src]
        prefixes.append(following)

    selected_counts = [0] * n
    suffixes = {0: 1}
    for bit in range(n - 1, -1, -1):
        preceding = {}
        for src, dst, chosen, local in graph[bit]:
            if local != "P" or dst not in suffixes:
                continue
            completions = suffixes[dst]
            preceding[src] = preceding.get(src, 0) + completions
            if chosen:
                selected_counts[bit] += prefixes[bit].get(src, 0) * completions
        suffixes = preceding
    return tuple(selected_counts)
