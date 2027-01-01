def verify(g, steps, weights):
    """Return the minimum weighted monochromatic clique count."""
    assert len(weights) == 3
    classes = {}
    sizes = []
    representatives = []
    for v, neighbors in enumerate(g):
        if neighbors not in classes:
            classes[neighbors] = len(sizes)
            sizes.append(0)
            representatives.append(v)
        sizes[classes[neighbors]] += 1

    order = [v for v, _ in steps]
    assert sorted(order) == list(range(len(sizes)))

    def bits(mask):
        while mask:
            bit = mask & -mask
            yield bit.bit_length() - 1
            mask ^= bit

    filled = [0] * len(order)
    retained = [0] * len(order)
    future = (1 << len(order)) - 1
    for v, mask in steps:
        future ^= 1 << v
        assert mask >= 0 and mask & ~future == 0 and mask.bit_count() <= 10
        filled[v] = mask
        for u in bits(mask):
            if g[representatives[v]] & (1 << representatives[u]):
                retained[v] |= 1 << u

    rank = {v: i for i, v in enumerate(order)}
    buckets = [[] for _ in order]
    answer = sum(weights)
    for v, mask in steps:
        separator = sorted(bits(mask), key=rank.__getitem__)
        assert all(
            filled[u] & (1 << w)
            for i, u in enumerate(separator) for w in separator[i + 1:]
        )
        scope = [v] + separator
        powers = {u: 3**i for i, u in enumerate(scope)}
        counts = [1] + [0] * ((1 << len(separator)) - 1)
        for subset in range(1, len(counts)):
            i = subset.bit_length() - 1
            u = separator[i]
            rest = subset ^ (1 << i)
            if retained[v] & (1 << u) and all(
                retained[separator[j]] & (1 << u) for j in bits(rest)
            ):
                counts[subset] = sizes[u] * counts[rest]
        for i in range(len(separator)):
            bit = 1 << i
            for subset in range(len(counts)):
                if subset & bit:
                    counts[subset] += counts[subset ^ bit]

        masks = [(0, 0, 0)]
        for i in range(len(separator)):
            masks = [
                tuple(part | ((1 << i) if c == color else 0)
                      for c, part in enumerate(parts))
                for color in range(3) for parts in masks
            ]
        totals = [
            weights[c] * sizes[v] * counts[parts[c]]
            for parts in masks for c in range(3)
        ]
        for child_scope, table in buckets[v]:
            child_powers = {u: 3**i for i, u in enumerate(child_scope)}
            for index in range(len(totals)):
                projection = sum(
                    (index // powers[u] % 3) * place
                    for u, place in child_powers.items()
                )
                totals[index] += table[projection]
        buckets[v].clear()
        minimum = [min(totals[i:i + 3]) for i in range(0, len(totals), 3)]
        if separator:
            buckets[separator[0]].append((separator, minimum))
        else:
            answer += minimum[0]
    return answer
