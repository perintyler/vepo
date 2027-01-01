_VERDICTS = "PUF"


def explain(n, signals, rules, mask):
    """Compute the original result and each selected bit's removal result."""
    saved_cost = [0] * n
    lost_value = [0] * n
    cost = value = 0
    for scope, charge, reward in signals:
        first = None
        for bit in scope:
            if mask & (1 << bit):
                if first is not None:
                    cost += charge
                    value += reward
                    break
                first = bit
        else:
            if first is not None:
                cost += charge
                value += reward
                saved_cost[first] += charge
                lost_value[first] += reward

    totals = [0, 0, 0]
    affected_u = [0] * n
    affected_f = [0] * n
    changed_worst = [0] * n
    for scope, table in rules:
        index = 0
        selected = []
        for i, bit in enumerate(scope):
            if mask & (1 << bit):
                position = 1 << i
                index |= position
                selected.append((bit, position))

        verdict = _VERDICTS.index(table[index])
        totals[verdict] += 1
        for bit, position in selected:
            affected_u[bit] += verdict == 1
            affected_f[bit] += verdict == 2
            changed = _VERDICTS.index(table[index ^ position])
            changed_worst[bit] = max(changed_worst[bit], changed)

    original = "F" if totals[2] else "U" if totals[1] else "P"
    lost = [None] * n
    for bit in range(n):
        if mask & (1 << bit):
            verdict = changed_worst[bit]
            if totals[2] > affected_f[bit]:
                verdict = 2
            elif totals[1] > affected_u[bit]:
                verdict = max(verdict, 1)
            lost[bit] = (_VERDICTS[verdict], saved_cost[bit], lost_value[bit])
    return original, cost, value, tuple(lost)
