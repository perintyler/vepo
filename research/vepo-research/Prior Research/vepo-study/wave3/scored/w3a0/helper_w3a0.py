def transitions(n, factors):
    """Compile the passing transitions between successive live-bit assignments."""
    ending = [[] for _ in range(n)]
    last_use = [-1] * n
    for scope, table in factors:
        if not scope:
            if table[0] != "P":
                return None
            continue
        end = max(scope)
        ending[end].append((tuple(1 << bit for bit in scope), table))
        for bit in scope:
            last_use[bit] = max(last_use[bit], end)

    expire = [0] * n
    for bit, end in enumerate(last_use):
        if end >= 0:
            expire[end] |= 1 << bit

    states = {0: 0}
    live = 0
    layers = []
    for bit, constraints in enumerate(ending):
        flag = 1 << bit
        live = (live | flag) & ~expire[bit]
        if last_use[bit] < 0:
            live &= ~flag
        next_states = {}
        rows = []
        for state in states:
            row = []
            for mask in (state, state | flag):
                for flags, table in constraints:
                    index = sum(1 << j for j, f in enumerate(flags) if mask & f)
                    if table[index] != "P":
                        row.append(-1)
                        break
                else:
                    next_mask = mask & live
                    row.append(next_states.setdefault(next_mask, len(next_states)))
            rows.append(tuple(row))
        if not next_states:
            return None
        layers.append((rows, len(next_states)))
        states = next_states
    return layers


def prefix_counts(layers):
    counts = [[1]]
    for rows, size in layers:
        following = [0] * size
        for count, row in zip(counts[-1], rows):
            for target in row:
                if target >= 0:
                    following[target] += count
        counts.append(following)
    return counts


def suffix_counts(layers):
    counts = [None] * len(layers) + [[1]]
    for index in range(len(layers) - 1, -1, -1):
        rows, _ = layers[index]
        following = counts[index + 1]
        counts[index] = [
            sum(following[target] for target in row if target >= 0)
            for row in rows
        ]
    return counts
