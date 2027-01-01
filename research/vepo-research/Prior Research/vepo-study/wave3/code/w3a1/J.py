from frontier import layers


def solve(n, factors, weights, origin):
    initial, graph = layers(n, factors)
    if initial != "P":
        return ((0,) * n,) * n

    suffix_counts = [{} for _ in range(n)] + [{0: 1}]
    for bit in range(n - 1, -1, -1):
        current = suffix_counts[bit]
        following = suffix_counts[bit + 1]
        for src, dst, chosen, local in graph[bit]:
            if local == "P" and dst in following:
                current[src] = current.get(src, 0) + following[dst]

    pairs = [[0] * n for _ in range(n)]
    # Each record holds the prefix count followed by counts selecting each bit.
    prefixes = {0: [1]}
    for bit, edges in enumerate(graph):
        following = {}
        suffix = suffix_counts[bit + 1]
        for src, dst, chosen, local in edges:
            if local != "P" or src not in prefixes or dst not in suffix:
                continue
            source = prefixes[src]
            if dst not in following:
                following[dst] = [0] * (bit + 2)
            target = following[dst]
            for index, count in enumerate(source):
                target[index] += count
            if chosen:
                target[bit + 1] += source[0]
                completions = suffix[dst]
                pairs[bit][bit] += source[0] * completions
                for earlier in range(bit):
                    count = source[earlier + 1] * completions
                    pairs[earlier][bit] += count
                    pairs[bit][earlier] += count
        prefixes = following

    return tuple(tuple(row) for row in pairs)
