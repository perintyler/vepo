"""Compile a frontier graph in original bit order."""


def compile_graph(n, signals, rules):
    verdicts = "PUF"
    constant = 0
    rule_closures = [[] for _ in range(n)]
    last_use = [-1] * n
    for scope, table in rules:
        if not scope:
            constant = max(constant, verdicts.index(table[0]))
            continue
        closing_bit = max(scope)
        weights = tuple(1 << bit for bit in scope)
        rule_closures[closing_bit].append((weights, table))
        for bit in scope:
            last_use[bit] = max(last_use[bit], closing_bit)

    forget_bits = [0] * n
    for bit, closing_bit in enumerate(last_use):
        if closing_bit > bit:
            forget_bits[closing_bit] |= 1 << bit

    signal_touches = [0] * n
    signal_forgets = [0] * n
    signal_closures = [[] for _ in range(n)]
    for row, (scope, cost, value) in enumerate(signals):
        if not scope:
            continue
        flag = 1 << row
        for bit in scope:
            signal_touches[bit] |= flag
        closing_bit = max(scope)
        signal_forgets[closing_bit] |= flag
        signal_closures[closing_bit].append((flag, cost, value))

    layers = []
    states = {(0, 0): 0}
    for bit in range(n):
        next_states = {}
        edges = []
        current_bit = 1 << bit
        for (rule_bits, active_signals), src in states.items():
            for choice in (0, 1):
                chosen_bits = rule_bits
                active = active_signals
                if choice:
                    chosen_bits |= current_bit
                    active |= signal_touches[bit]

                verdict = 0
                for weights, table in rule_closures[bit]:
                    index = 0
                    for position, weight in enumerate(weights):
                        if chosen_bits & weight:
                            index |= 1 << position
                    verdict = max(verdict, verdicts.index(table[index]))
                    if verdict == 2:
                        break

                cost = value = 0
                for flag, row_cost, row_value in signal_closures[bit]:
                    if active & flag:
                        cost += row_cost
                        value += row_value

                remaining_bits = rule_bits & ~forget_bits[bit]
                if choice and last_use[bit] > bit:
                    remaining_bits |= current_bit
                signature = (remaining_bits, active & ~signal_forgets[bit])
                dst = next_states.setdefault(signature, len(next_states))
                edges.append((src, dst, choice, verdicts[verdict], cost, value))

        layers.append(tuple(edges))
        states = next_states

    return verdicts[constant], tuple(layers)
