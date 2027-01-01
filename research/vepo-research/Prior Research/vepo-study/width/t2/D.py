def budget(costs, limit):
    unavailable = limit + 1
    length = len(costs)
    # Each row records the cheapest feasible cost for each suffix cardinality.
    cheapest = [[0] + [unavailable] * length for _ in range(length + 1)]
    for index in range(length - 1, -1, -1):
        cost = costs[index]
        later = cheapest[index + 1]
        current = cheapest[index]
        for count in range(1, length - index + 1):
            current[count] = later[count]
            if cost is not None:
                current[count] = min(current[count], cost + later[count - 1])

    count = max(count for count, cost in enumerate(cheapest[0]) if cost <= limit)
    selected = []
    for index, cost in enumerate(costs):
        if not count:
            break
        if cost is not None and cost + cheapest[index + 1][count - 1] <= limit:
            selected.append(index)
            limit -= cost
            count -= 1
    return tuple(selected)
