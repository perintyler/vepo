from frontier import layers


def solve(n, factors, weights, origin):
    initial, graph = layers(n, factors)
    if initial != "P":
        return (None,) * n

    prefix_best = [{0: 0}]
    for bit, edges in enumerate(graph):
        previous = prefix_best[-1]
        following = {}
        for src, dst, chosen, local in edges:
            if local != "P" or src not in previous:
                continue
            candidate = previous[src] + chosen * weights[bit]
            if dst not in following or candidate > following[dst]:
                following[dst] = candidate
        prefix_best.append(following)

    answers = [None] * n
    suffix_best = {0: 0}
    for bit in range(n - 1, -1, -1):
        previous = {}
        prefix = prefix_best[bit]
        opposite = 1 ^ ((origin >> bit) & 1)
        for src, dst, chosen, local in graph[bit]:
            if local != "P" or dst not in suffix_best:
                continue
            candidate = suffix_best[dst] + chosen * weights[bit]
            if src not in previous or candidate > previous[src]:
                previous[src] = candidate
            if chosen == opposite and src in prefix:
                utility = prefix[src] + candidate
                if answers[bit] is None or utility > answers[bit]:
                    answers[bit] = utility
        suffix_best = previous

    return tuple(answers)
