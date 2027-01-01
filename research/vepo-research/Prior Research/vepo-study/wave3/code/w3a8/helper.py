def passing_transitions(n, factors):
    """Build transitions on the reachable assignments to each frontier."""
    ending = [[] for _ in range(n)]
    last_use = list(range(n))
    for scope, table in factors:
        if not scope:
            if table != "P":
                return None
            continue
        end = max(scope)
        ending[end].append((tuple(1 << bit for bit in scope), table))
        for bit in scope:
            last_use[bit] = max(last_use[bit], end)

    expiring = [0] * n
    for bit, end in enumerate(last_use):
        expiring[end] |= 1 << bit

    layers = []
    frontier = 0
    reachable = {0}
    for i, checks in enumerate(ending):
        bit = 1 << i
        frontier = (frontier | bit) & ~expiring[i]
        layer = {}
        targets = set()
        for state in reachable:
            successors = []
            for assignment in (state, state | bit):
                for scope, table in checks:
                    index = sum(
                        1 << j for j, scoped_bit in enumerate(scope)
                        if assignment & scoped_bit
                    )
                    if table[index] != "P":
                        successors.append(None)
                        break
                else:
                    successor = assignment & frontier
                    successors.append(successor)
                    targets.add(successor)
            layer[state] = tuple(successors)
        if not targets:
            return None
        layers.append(layer)
        reachable = targets
    return layers
