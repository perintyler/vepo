def separator(order, scopes):
    """Find the processed indices that still share a scope with future ones."""
    positions = {index: position for position, index in enumerate(order)}
    last = positions.copy()
    for scope in scopes:
        if scope:
            end = max(positions[index] for index in scope)
            for index in scope:
                last[index] = max(last[index], end)

    expires = [[] for _ in order]
    for index in order:
        if positions[index] < last[index]:
            expires[last[index]].append(index)

    active = set()
    result = [()]
    for position, index in enumerate(order):
        active.difference_update(expires[position])
        if position < last[index]:
            active.add(index)
        result.append(tuple(sorted(active)))
    return result
