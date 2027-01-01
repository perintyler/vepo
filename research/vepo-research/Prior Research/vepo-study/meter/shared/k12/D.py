from frontier import layers


def solve(n, factors, weights, origin):
    initial, graph = layers(n, factors)
    result = [0] * n
    if initial != "P":
        return tuple(result)

    forward = {0: 1}
    for edges in graph:
        following = {}
        for src, dst, chosen, local in edges:
            if local == "P":
                following[dst] = following.get(dst, 0) + forward.get(src, 0)
        forward = following

    backward = {0: 1}
    for bit in range(n - 1, -1, -1):
        preceding = {}
        for src, dst, chosen, local in graph[bit]:
            if local == "P":
                preceding[src] = preceding.get(src, 0) + backward.get(dst, 0)
        for src, dst, chosen, local in graph[bit]:
            if chosen and local == "P":
                result[bit] += forward.get(src, 0) * backward.get(dst, 0)
        backward = preceding
    return tuple(result)
