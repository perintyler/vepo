def passing_layers(n, factors):
    """Build transitions between assignments to the live processed bits."""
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

    forgotten = [0] * n
    for bit, end in enumerate(last_use):
        forgotten[end] |= 1 << bit

    layers = []
    states = {0}
    for i, checks in enumerate(ending):
        transitions = []
        next_states = set()
        for state in states:
            for selected in (0, 1):
                assignment = state | (selected << i)
                for masks, table in checks:
                    index = sum(
                        bool(assignment & mask) << j for j, mask in enumerate(masks)
                    )
                    if table[index] != "P":
                        break
                else:
                    successor = assignment & ~forgotten[i]
                    transitions.append((state, selected, successor))
                    next_states.add(successor)
        if not next_states:
            return None
        layers.append(transitions)
        states = next_states
    return layers
