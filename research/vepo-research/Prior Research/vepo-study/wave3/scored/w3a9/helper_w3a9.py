def build_layers(n, factors):
    """Map each reachable frontier to its successors for choices 0 and 1."""
    ending = [[] for _ in range(n)]
    last_use = list(range(n))
    for scope, table in factors:
        if not scope:
            if table[0] != "P":
                return None
            continue
        end = max(scope)
        ending[end].append((scope, table))
        for bit in scope:
            last_use[bit] = max(last_use[bit], end)

    expiring = [0] * n
    for bit, end in enumerate(last_use):
        expiring[end] |= 1 << bit

    layers = []
    reachable = {0}
    keep = 0
    for index, constraints in enumerate(ending):
        bit_mask = 1 << index
        keep = (keep | bit_mask) & ~expiring[index]
        transitions = {}
        successors = set()
        for state in reachable:
            choices = []
            for extended in (state, state | bit_mask):
                for scope, table in constraints:
                    offset = sum(
                        ((extended >> bit) & 1) << position
                        for position, bit in enumerate(scope)
                    )
                    if table[offset] != "P":
                        choices.append(None)
                        break
                else:
                    successor = extended & keep
                    choices.append(successor)
                    successors.add(successor)
            transitions[state] = tuple(choices)
        if not successors:
            return None
        layers.append(transitions)
        reachable = successors
    return layers
