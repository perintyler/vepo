def solve(n, factors, weights, origin):
    """Return, for each bit, how many globally passing masks select it."""
    if any(not table[0] == "P" for scope, table in factors if not scope):
        return (0,) * n

    closing = [[] for _ in range(n)]
    last_use = [-1] * n
    for scope, table in factors:
        if scope:
            end = max(scope)
            closing[end].append((scope, table))
            for bit in scope:
                if end > bit:
                    last_use[bit] = max(last_use[bit], end)

    # A processed bit remains in the state precisely while some factor
    # containing it still has an unprocessed bit.
    live = []
    states = {0: (1, (0,) * n)}
    for bit in range(n):
        old_live = live
        new_live = [b for b in old_live if last_use[b] > bit]
        if last_use[bit] > bit:
            new_live.append(bit)
        old_pos = {b: j for j, b in enumerate(old_live)}
        new_pos = {b: j for j, b in enumerate(new_live)}
        next_states = {}

        for encoded, (count, selected) in states.items():
            prior = {b: (encoded >> j) & 1 for b, j in old_pos.items()}
            for choice in (0, 1):
                prior[bit] = choice
                valid = True
                for scope, table in closing[bit]:
                    index = 0
                    for j, member in enumerate(scope):
                        index |= prior[member] << j
                    if table[index] != "P":
                        valid = False
                        break
                if not valid:
                    continue

                key = 0
                for member, j in new_pos.items():
                    key |= prior[member] << j
                old_count, old_selected = next_states.get(key, (0, (0,) * n))
                if choice:
                    updated = tuple(old_selected[j] + (count if j == bit else selected[j])
                                    for j in range(n))
                else:
                    updated = tuple(old_selected[j] + selected[j] for j in range(n))
                next_states[key] = (old_count + count, updated)
        states = next_states
        live = new_live

    result = [0] * n
    for _, selected in states.values():
        for i, value in enumerate(selected):
            result[i] += value
    return tuple(result)
