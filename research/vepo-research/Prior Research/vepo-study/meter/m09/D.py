def solve(n, factors, weights, origin):
    """Count passing assignments that select each bit."""
    closing = [[] for _ in range(n)]
    last_use = list(range(n))
    for scope, table in factors:
        if "P" not in table:
            return (0,) * n
        if not scope or table.count("P") == len(table):
            continue
        end = max(scope)
        closing[end].append((tuple(1 << bit for bit in scope), table))
        for bit in scope:
            last_use[bit] = max(last_use[bit], end)

    expiring = [0] * n
    for bit, end in enumerate(last_use):
        expiring[end] |= 1 << bit

    prefixes = [{0: 1}]
    transitions = []
    for bit, constraints in enumerate(closing):
        choice_bit = 1 << bit
        keep = ~expiring[bit]
        next_prefixes = {}
        edges = []
        for prefix, count in prefixes[-1].items():
            for choice in (0, choice_bit):
                assignment = prefix | choice
                for scope_bits, table in constraints:
                    index = sum(
                        1 << position
                        for position, scope_bit in enumerate(scope_bits)
                        if assignment & scope_bit
                    )
                    if table[index] != "P":
                        break
                else:
                    target = assignment & keep
                    edges.append((prefix, target, choice))
                    next_prefixes[target] = next_prefixes.get(target, 0) + count
        if not next_prefixes:
            return (0,) * n
        prefixes.append(next_prefixes)
        transitions.append(edges)

    result = [0] * n
    suffixes = {0: 1}
    for bit in range(n - 1, -1, -1):
        previous_suffixes = {}
        for prefix, target, choice in transitions[bit]:
            count = suffixes.get(target, 0)
            if count:
                previous_suffixes[prefix] = previous_suffixes.get(prefix, 0) + count
                if choice:
                    result[bit] += prefixes[bit][prefix] * count
        suffixes = previous_suffixes
    return tuple(result)
