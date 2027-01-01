from frontier import layers


def solve(n, factors, weights, origin):
    initial, graph = layers(n, factors)
    if initial != "P":
        return ((0,) * n,) * n

    suffix_counts = [{} for _ in range(n + 1)]
    suffix_counts[n][0] = 1
    for bit in range(n - 1, -1, -1):
        counts = suffix_counts[bit]
        next_counts = suffix_counts[bit + 1]
        for src, dst, _, local in graph[bit]:
            if local == "P" and dst in next_counts:
                counts[src] = counts.get(src, 0) + next_counts[dst]

    rows = [[0] * n for _ in range(n)]
    prefixes = {0: (1, [])}
    for bit, edges in enumerate(graph):
        next_prefixes = {}
        row = rows[bit]
        for src, dst, chosen, local in edges:
            if local != "P" or src not in prefixes or dst not in suffix_counts[bit + 1]:
                continue
            total, selected = prefixes[src]
            suffixes = suffix_counts[bit + 1][dst]
            if chosen:
                row[bit] += total * suffixes
                for earlier, count in enumerate(selected):
                    row[earlier] += count * suffixes

            if dst in next_prefixes:
                next_total, next_selected = next_prefixes[dst]
            else:
                next_total, next_selected = 0, [0] * (bit + 1)
            for earlier, count in enumerate(selected):
                next_selected[earlier] += count
            if chosen:
                next_selected[bit] += total
            next_prefixes[dst] = (next_total + total, next_selected)
        prefixes = next_prefixes
        for earlier in range(bit):
            rows[earlier][bit] = row[earlier]

    return tuple(tuple(row) for row in rows)
