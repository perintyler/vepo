from bisect import bisect_left, insort


def separator(order, scopes):
    """Return the sorted processed boundary after each prefix of order."""
    n = len(order)
    positions = [0] * n
    for position, index in enumerate(order):
        positions[index] = position

    last = positions.copy()
    for scope in scopes:
        if scope:
            end = max(positions[index] for index in scope)
            for index in scope:
                last[index] = max(last[index], end)

    expires = [[] for _ in order]
    active = []
    result = [()]
    for position, index in enumerate(order):
        for expired in expires[position]:
            active.pop(bisect_left(active, expired))
        if last[index] > position:
            insort(active, index)
            expires[last[index]].append(index)
        result.append(tuple(active))
    return result
