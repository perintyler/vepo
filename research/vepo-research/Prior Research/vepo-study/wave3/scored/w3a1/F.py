from frontier import layers


def solve(n, factors, weights, origin):
    initial, graph = layers(n, factors)
    if initial != "P":
        return 0

    prefix_counts = [{0: 1}]
    for edges in graph:
        current = prefix_counts[-1]
        following = {}
        for src, dst, chosen, local in edges:
            if local == "P" and src in current:
                following[dst] = following.get(dst, 0) + current[src]
        prefix_counts.append(following)

    # Work backward from the terminal vertex along the high bits of origin.
    suffix = {0}
    below = 0
    for bit in range(n - 1, -1, -1):
        equal_bit = (origin >> bit) & 1
        previous = set()
        for src, dst, chosen, local in graph[bit]:
            if local != "P" or dst not in suffix:
                continue
            if chosen == equal_bit:
                previous.add(src)
            elif equal_bit:
                below += prefix_counts[bit].get(src, 0)
        suffix = previous

    return below
