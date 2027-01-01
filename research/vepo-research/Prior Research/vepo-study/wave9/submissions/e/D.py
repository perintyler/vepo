def explain(n, signals, rules, mask):
    cost = value = 0
    saved_cost = [0] * n
    lost_value = [0] * n
    for scope, row_cost, row_value in signals:
        sole_member = None
        for bit in scope:
            if not mask & (1 << bit):
                continue
            if sole_member is not None:
                cost += row_cost
                value += row_value
                break
            sole_member = bit
        else:
            if sole_member is not None:
                cost += row_cost
                value += row_value
                saved_cost[sole_member] += row_cost
                lost_value[sole_member] += row_value

    ranks = {"P": 0, "U": 1, "F": 2}
    verdicts = "PUF"
    counts = [0, 0, 0]
    deltas = [[0, 0, 0] for _ in range(n)]
    for scope, table in rules:
        index = 0
        selected = []
        for position, bit in enumerate(scope):
            if mask & (1 << bit):
                table_bit = 1 << position
                selected.append((bit, table_bit))
                index |= table_bit
        rank = ranks[table[index]]
        counts[rank] += 1
        for bit, table_bit in selected:
            new_rank = ranks[table[index ^ table_bit]]
            if new_rank != rank:
                deltas[bit][rank] -= 1
                deltas[bit][new_rank] += 1

    rank = 2 if counts[2] else 1 if counts[1] else 0
    lost = [None] * n
    for bit, delta in enumerate(deltas):
        if mask & (1 << bit):
            new_rank = 2 if counts[2] + delta[2] else 1 if counts[1] + delta[1] else 0
            lost[bit] = (verdicts[new_rank], saved_cost[bit], lost_value[bit])
    return verdicts[rank], cost, value, tuple(lost)
