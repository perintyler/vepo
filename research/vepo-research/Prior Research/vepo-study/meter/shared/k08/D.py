from frontier import layers


def solve(n, factors, weights, origin):
    initial, graph = layers(n, factors)
    if initial != "P":
        return (0,) * n

    forward = [{0: 1}]
    for edges in graph:
        following = {}
        for src, dst, chosen, local in edges:
            if local == "P":
                count = forward[-1].get(src, 0)
                if count:
                    following[dst] = following.get(dst, 0) + count
        forward.append(following)

    backward = [None] * (n + 1)
    backward[n] = {0: 1}
    for i in range(n - 1, -1, -1):
        counts = {}
        for src, dst, chosen, local in graph[i]:
            if local == "P":
                count = backward[i + 1].get(dst, 0)
                if count:
                    counts[src] = counts.get(src, 0) + count
        backward[i] = counts

    selected = [0] * n
    for i, edges in enumerate(graph):
        for src, dst, chosen, local in edges:
            if chosen and local == "P":
                selected[i] += forward[i].get(src, 0) * backward[i + 1].get(dst, 0)
    return tuple(selected)
