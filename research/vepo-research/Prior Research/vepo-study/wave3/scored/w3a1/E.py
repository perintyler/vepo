from frontier import layers


def solve(n, factors, weights, origin):
    initial, graph = layers(n, factors)
    if initial != "P":
        return None

    prefix_counts = [{0: 1}]
    for edges in graph:
        current = prefix_counts[-1]
        following = {}
        for src, dst, chosen, local in edges:
            if local == "P" and src in current:
                following[dst] = following.get(dst, 0) + current[src]
        prefix_counts.append(following)

    rank = origin
    if not 0 <= rank < prefix_counts[-1].get(0, 0):
        return None

    # Descend in numeric order by choosing the highest remaining bit first.
    suffix = {0}
    mask = 0
    for bit in range(n - 1, -1, -1):
        sources = (set(), set())
        zero_count = 0
        for src, dst, chosen, local in graph[bit]:
            if local != "P" or dst not in suffix:
                continue
            sources[chosen].add(src)
            if not chosen:
                zero_count += prefix_counts[bit].get(src, 0)
        if rank < zero_count:
            suffix = sources[0]
        else:
            rank -= zero_count
            mask |= 1 << bit
            suffix = sources[1]

    return mask
