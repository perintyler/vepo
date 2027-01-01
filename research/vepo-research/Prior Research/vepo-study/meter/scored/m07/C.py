def solve(n, factors, weights, origin):
    ending = [[] for _ in range(n)]
    last_use = list(range(n))
    for scope, table in factors:
        if not scope:
            if table != "P":
                return None
            continue
        end = max(scope)
        ending[end].append((scope, table))
        for bit in scope:
            last_use[bit] = max(last_use[bit], end)

    retiring = [0] * n
    for bit, end in enumerate(last_use):
        retiring[end] |= 1 << bit

    # Future factors can distinguish prefixes only by their live bits.
    # Among prefixes with the same live bits, every suffix adds the
    # same distance, utility and mask contributions.
    best = {0: (0, 0, 0)}
    live = 0
    for bit, weight in enumerate(weights):
        flag = 1 << bit
        origin_bit = (origin >> bit) & 1
        live = (live | flag) & ~retiring[bit]
        next_best = {}
        for frontier, (distance, negative_utility, mask) in best.items():
            for value in (0, 1):
                chosen = flag if value else 0
                extended = frontier | chosen
                for scope, table in ending[bit]:
                    index = sum(
                        ((extended >> member) & 1) << offset
                        for offset, member in enumerate(scope)
                    )
                    if table[index] != "P":
                        break
                else:
                    state = extended & live
                    score = (
                        distance + (value ^ origin_bit),
                        negative_utility - value * weight,
                        mask | chosen,
                    )
                    previous = next_best.get(state)
                    if previous is None or score < previous:
                        next_best[state] = score
        if not next_best:
            return None
        best = next_best

    return best[0][2]
