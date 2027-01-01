def solve(n, factors, weights, origin):
    ends = [[] for _ in range(n)]
    last = list(range(n))
    for scope, table in factors:
        if not scope:
            if table != "P":
                return (0,) * n
            continue
        end = max(scope)
        ends[end].append((scope, table))
        for bit in scope:
            last[bit] = max(last[bit], end)

    forget = [0] * n
    for bit, end in enumerate(last):
        forget[end] |= 1 << bit

    layers = []
    counts = {0: 1}
    for bit, checks in enumerate(ends):
        next_counts = {}
        transitions = []
        select = 1 << bit
        keep = ~forget[bit]
        for state, prefixes in counts.items():
            for selected, choice in enumerate((state, state | select)):
                for scope, table in checks:
                    index = sum(
                        ((choice >> member) & 1) << position
                        for position, member in enumerate(scope)
                    )
                    if table[index] != "P":
                        break
                else:
                    key = choice & keep
                    next_counts[key] = next_counts.get(key, 0) + prefixes
                    transitions.append((state, key, selected, prefixes))
        layers.append(transitions)
        counts = next_counts

    # Pair each prefix that selects this bit with every valid suffix.
    result = [0] * n
    suffix_counts = {0: 1}
    for bit in range(n - 1, -1, -1):
        previous = {}
        for state, key, selected, prefixes in layers[bit]:
            suffixes = suffix_counts.get(key, 0)
            previous[state] = previous.get(state, 0) + suffixes
            if selected:
                result[bit] += prefixes * suffixes
        suffix_counts = previous
    return tuple(result)
