def solve(n, factors, weights, origin):
    checks_at = [[] for _ in range(n)]
    last_use = list(range(n))
    for scope, table in factors:
        if not scope:
            if table != "P":
                return None
            continue

        end = max(scope)
        checks_at[end].append((tuple(1 << bit for bit in scope), table))
        for bit in scope:
            last_use[bit] = max(last_use[bit], end)

    forget_at = [0] * n
    for bit, end in enumerate(last_use):
        forget_at[end] |= 1 << bit

    # A live assignment needs only its best (utility, negative full mask).
    states = {0: (0, 0)}
    for bit, weight in enumerate(weights):
        bit_mask = 1 << bit
        checks = checks_at[bit]
        keep = ~forget_at[bit]
        next_states = {}
        for live, (utility, negative_mask) in states.items():
            for selection, gain in ((0, 0), (bit_mask, weight)):
                chosen = live | selection
                for scope_masks, table in checks:
                    index = sum(
                        1 << offset
                        for offset, mask in enumerate(scope_masks)
                        if chosen & mask
                    )
                    if table[index] != "P":
                        break
                else:
                    key = chosen & keep
                    candidate = (utility + gain, negative_mask - selection)
                    incumbent = next_states.get(key)
                    if incumbent is None or candidate > incumbent:
                        next_states[key] = candidate
        if not next_states:
            return None
        states = next_states

    return -states[0][1]
