_VERDICTS = "PUF"


def compile_graph(n, signals, rules):
    """Compile the live rule bits and signal flags at each consecutive cut."""
    closing_rules = [[] for _ in range(n)]
    last_use = [-1] * n
    constant = 0
    for scope, table in rules:
        if not scope:
            constant = max(constant, _VERDICTS.index(table[0]))
            continue
        end = max(scope)
        closing_rules[end].append((tuple(1 << bit for bit in scope), table))
        for bit in scope:
            last_use[bit] = max(last_use[bit], end)

    expire_bits = [0] * n
    for bit, end in enumerate(last_use):
        if end > bit:
            expire_bits[end] |= 1 << bit

    closing_signals = [[] for _ in range(n)]
    touched_flags = [0] * n
    expire_flags = [0] * n
    for row, (scope, cost, value) in enumerate(signals):
        if not scope:
            continue
        flag = 1 << row
        end = max(scope)
        closing_signals[end].append((flag, cost, value))
        expire_flags[end] |= flag
        for bit in scope:
            touched_flags[bit] |= flag

    layers = []
    sources = {(0, 0): 0}
    live_bits = 0
    for bit in range(n):
        if last_use[bit] > bit:
            live_bits |= 1 << bit
        live_bits &= ~expire_bits[bit]

        edges = []
        destinations = {}
        for (bits, flags), src in sources.items():
            for choice in (0, 1):
                assigned = bits | (choice << bit)
                active = flags | (touched_flags[bit] if choice else 0)
                verdict = 0
                for positions, table in closing_rules[bit]:
                    index = sum(1 << i for i, position in enumerate(positions)
                                if assigned & position)
                    verdict = max(verdict, _VERDICTS.index(table[index]))

                cost = value = 0
                for flag, charge, reward in closing_signals[bit]:
                    if active & flag:
                        cost += charge
                        value += reward

                state = (assigned & live_bits, active & ~expire_flags[bit])
                dst = destinations.setdefault(state, len(destinations))
                edges.append((src, dst, choice, _VERDICTS[verdict], cost, value))
        layers.append(tuple(edges))
        sources = destinations

    return _VERDICTS[constant], tuple(layers)
