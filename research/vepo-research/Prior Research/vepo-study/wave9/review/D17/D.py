def explain(n, signals, rules, mask):
    verdicts = 'PUF'
    rank = {'P': 0, 'U': 1, 'F': 2}
    rule_values = []
    rule_by_bit = [[] for _ in range(n)]
    for scope, table in rules:
        idx = sum(((mask >> bit) & 1) << j for j, bit in enumerate(scope))
        old = table[idx]
        rule_values.append(old)
        ri = len(rule_values) - 1
        for j, bit in enumerate(scope):
            if mask >> bit & 1:
                rule_by_bit[bit].append((ri, table[idx - (1 << j)], old))
    counts = [0, 0, 0]
    for v in rule_values:
        counts[rank[v]] += 1
    def worst(c):
        return verdicts[max((i for i, x in enumerate(c) if x), default=0)]
    verdict = worst(counts)

    cost = value = 0
    signal_by_bit = [[] for _ in range(n)]
    for scope, c, v in signals:
        active = False
        selected = []
        for bit in scope:
            if mask >> bit & 1:
                active = True
                selected.append(bit)
        if active:
            cost += c
            value += v
            for bit in selected:
                signal_by_bit[bit].append((len(selected), c, v))

    lost = [None] * n
    for bit in range(n):
        if not (mask >> bit & 1):
            continue
        saved = value_lost = 0
        for selected_count, c, v in signal_by_bit[bit]:
            if selected_count == 1:
                saved += c
                value_lost += v
        changed = {}
        for ri, new, old in rule_by_bit[bit]:
            if new != old:
                changed[ri] = (old, new)
        after = counts.copy()
        for old, new in changed.values():
            after[rank[old]] -= 1
            after[rank[new]] += 1
        lost[bit] = (worst(after), saved, value_lost)
    return verdict, cost, value, tuple(lost)
