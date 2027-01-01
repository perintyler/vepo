def budget(costs, limit):
    """Choose the most items affordable, breaking ties by index."""
    suffix = [None] * (len(costs) + 1)
    suffix[-1] = [0]
    for index in range(len(costs) - 1, -1, -1):
        cost = costs[index]
        later = suffix[index + 1]
        if cost is None:
            suffix[index] = later
            continue
        # Entry k is the minimum cost of choosing exactly k items.
        suffix[index] = [0] + [
            min(later[k], cost + later[k - 1])
            for k in range(1, len(later))
        ] + [cost + later[-1]]

    needed = max(k for k, cost in enumerate(suffix[0]) if cost <= limit)
    chosen = []
    for index, cost in enumerate(costs):
        if not needed:
            break
        later = suffix[index + 1]
        if cost is not None and needed <= len(later):
            if cost + later[needed - 1] <= limit:
                chosen.append(index)
                limit -= cost
                needed -= 1
    return tuple(chosen)
