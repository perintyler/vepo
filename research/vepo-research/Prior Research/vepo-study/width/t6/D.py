def budget(costs, limit):
    """Choose the largest affordable set, breaking ties by index order."""
    n = len(costs)
    unreachable = limit + 1
    minimum = [None] * (n + 1)
    minimum[n] = [0]

    # minimum[i][k] is the cheapest way to take k entries from costs[i:].
    for i in range(n - 1, -1, -1):
        cost = costs[i]
        suffix = minimum[i + 1]
        if cost is None:
            minimum[i] = suffix
            continue
        current = suffix + [unreachable]
        for k, previous_cost in enumerate(suffix, start=1):
            current[k] = min(current[k], previous_cost + cost)
        minimum[i] = current

    needed = max(k for k, cost in enumerate(minimum[0]) if cost <= limit)
    chosen = []
    for i, cost in enumerate(costs):
        if needed == 0:
            break
        suffix = minimum[i + 1]
        # Take the earliest index that still permits an optimal completion.
        if (
            cost is not None
            and needed <= len(suffix)
            and cost + suffix[needed - 1] <= limit
        ):
            chosen.append(i)
            limit -= cost
            needed -= 1
    return tuple(chosen)
