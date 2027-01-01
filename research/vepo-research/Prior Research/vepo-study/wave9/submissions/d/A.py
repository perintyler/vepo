_VERDICT_RANK = {"P": 0, "U": 1, "F": 2}


def compile_graph(n, signals, rules):
    """Compile bit decisions into layers indexed by their live state."""
    signal_touches = [0] * n
    signal_expires = [0] * n
    closing_signals = [[] for _ in range(n)]
    for row, (scope, cost, value) in enumerate(signals):
        if not scope:
            continue
        last = max(scope)
        flag = 1 << row
        closing_signals[last].append((flag, cost, value))
        signal_expires[last] |= flag
        for bit in scope:
            if bit != last:
                signal_touches[bit] |= flag

    constant_rank = 0
    closing_rules = [[] for _ in range(n)]
    last_rule_use = list(range(n))
    for scope, table in rules:
        if not scope:
            constant_rank = max(constant_rank, _VERDICT_RANK[table[0]])
            continue
        last = max(scope)
        closing_rules[last].append((scope, table))
        for bit in scope:
            last_rule_use[bit] = max(last_rule_use[bit], last)

    rule_expires = [0] * n
    for bit, last in enumerate(last_rule_use):
        rule_expires[last] |= 1 << bit

    states = [(0, 0)]
    layers = []
    for bit in range(n):
        edges = []
        next_ids = {}
        for src, (rule_bits, signal_flags) in enumerate(states):
            for choice in (0, 1):
                selected = rule_bits | (choice << bit)
                rank = 0
                for scope, table in closing_rules[bit]:
                    index = 0
                    for offset, member in enumerate(scope):
                        index |= ((selected >> member) & 1) << offset
                    rank = max(rank, _VERDICT_RANK[table[index]])

                cost = value = 0
                for flag, charge, reward in closing_signals[bit]:
                    if choice or signal_flags & flag:
                        cost += charge
                        value += reward

                flags = signal_flags
                if choice:
                    flags |= signal_touches[bit]
                state = (
                    selected & ~rule_expires[bit],
                    flags & ~signal_expires[bit],
                )
                dst = next_ids.setdefault(state, len(next_ids))
                edges.append((src, dst, choice, "PUF"[rank], cost, value))
        layers.append(tuple(edges))
        states = list(next_ids)

    return "PUF"[constant_rank], tuple(layers)
