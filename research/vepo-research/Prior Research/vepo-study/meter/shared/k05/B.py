from frontier import layers


def solve(n, factors, weights, origin):
    initial, graph = layers(n, factors)
    if initial != "P":
        return None

    # Each cut vertex retains its best prefix: future choices depend only on
    # that vertex, so utility and then numeric mask determine dominance.
    current = {0: (0, 0)}
    for bit, edges in enumerate(graph):
        following = {}
        for src, dst, chosen, local in edges:
            if local != "P":
                continue
            prefix = current.get(src)
            if prefix is None:
                continue
            utility = prefix[0] + (weights[bit] if chosen else 0)
            mask = prefix[1] | (chosen << bit)
            old = following.get(dst)
            if old is None or utility > old[0] or (utility == old[0] and mask < old[1]):
                following[dst] = (utility, mask)
        current = following
    result = current.get(0)
    return None if result is None else result[1]
