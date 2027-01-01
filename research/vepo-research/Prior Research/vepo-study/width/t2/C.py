def separator(order, scopes):
    size = len(order)
    position = [0] * size
    for offset, index in enumerate(order):
        position[index] = offset

    last = position.copy()
    for scope in scopes:
        if scope:
            end = max(position[index] for index in scope)
            for index in scope:
                last[index] = max(last[index], end)

    expiry = [[] for _ in order]
    active = set()
    result = [()]
    for offset, index in enumerate(order):
        active.difference_update(expiry[offset])
        if last[index] > offset:
            active.add(index)
            expiry[last[index]].append(index)
        result.append(tuple(sorted(active)))
    return result
