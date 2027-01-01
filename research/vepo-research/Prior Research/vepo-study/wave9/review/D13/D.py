_RANK = {"P": 0, "U": 1, "F": 2}
_VERDICT = ("P", "U", "F")


def explain(n, signals, rules, mask):
    selected = [i for i in range(n) if mask >> i & 1]
    deltas = [[0, 0, 0] for _ in range(n)]
    savings = [0] * n
    lost_values = [0] * n
    totals = [0, 0, 0]
    cost = value = 0
    for scope, c, v in signals:
        chosen = [x for x in scope if mask >> x & 1]
        if chosen:
            cost += c
            value += v
            if len(chosen) == 1:
                savings[chosen[0]] += c
                lost_values[chosen[0]] += v

    rule_info = []
    for scope, table in rules:
        idx = sum((mask >> bit & 1) << j for j, bit in enumerate(scope))
        verdict = table[idx]
        totals[_RANK[verdict]] += 1
        rule_info.append((scope, table, idx, verdict))

    for scope, table, idx, verdict in rule_info:
        old = _RANK[verdict]
        for j, bit in enumerate(scope):
            if mask >> bit & 1:
                new = _RANK[table[idx ^ (1 << j)]]
                deltas[bit][old] -= 1
                deltas[bit][new] += 1

    result = [None] * n
    for bit in selected:
        counts = [totals[k] + deltas[bit][k] for k in range(3)]
        after = _VERDICT[2] if counts[2] else (_VERDICT[1] if counts[1] else _VERDICT[0])
        result[bit] = (after, savings[bit], lost_values[bit])
    return ( _VERDICT[2] if totals[2] else (_VERDICT[1] if totals[1] else _VERDICT[0]),
             cost, value, tuple(result) )
