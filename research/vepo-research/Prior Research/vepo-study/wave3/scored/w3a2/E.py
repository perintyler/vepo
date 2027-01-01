from frontier import layers


def solve(n, factors, weights, origin):
    initial, graph = layers(n, factors)
    if initial != "P":
        return None

    prefixes = [{0: 1}]
    for edges in graph:
        previous = prefixes[-1]
        current = {}
        for src, dst, chosen, local in edges:
            if local == "P" and src in previous:
                current[dst] = current.get(dst, 0) + previous[src]
        prefixes.append(current)

    rank = origin
    if rank < 0 or rank >= prefixes[-1].get(0, 0):
        return None

    mask = 0
    viable = {0}
    for bit in range(n - 1, -1, -1):
        zero_sources = set()
        one_sources = set()
        zero_count = 0
        for src, dst, chosen, local in graph[bit]:
            if local != "P" or dst not in viable or src not in prefixes[bit]:
                continue
            if chosen:
                one_sources.add(src)
            else:
                zero_sources.add(src)
                zero_count += prefixes[bit][src]
        if rank < zero_count:
            viable = zero_sources
        else:
            rank -= zero_count
            mask |= 1 << bit
            viable = one_sources
    return mask
