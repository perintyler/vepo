def order(n, signals, rules):
    """Greedily choose the next bit by the specified frontier score."""
    scopes = [(tuple(s), False) for s, _, _ in signals]
    scopes += [(tuple(s), True) for s, _ in rules]
    remaining = set(range(n))
    assigned = set()
    result = []
    while remaining:
        best = None
        for b in remaining:
            a = assigned | {b}
            weight = opens = 0
            for scope, is_rule in scopes:
                if any(x in a for x in scope) and any(x not in a for x in scope):
                    opens += 1
                    weight += len(set(scope) & a) if is_rule else 1
            score = (weight, opens, b)
            if best is None or score < best[0]:
                best = (score, b)
        b = best[1]
        result.append(b)
        remaining.remove(b)
        assigned.add(b)
    return tuple(result)


def remap(permutation, signals, rules):
    positions = {bit: i for i, bit in enumerate(permutation)}
    return ([(tuple(positions[x] for x in scope), cost, value)
             for scope, cost, value in signals],
            [(tuple(positions[x] for x in scope), table)
             for scope, table in rules])


def restore(permutation, mask):
    original = 0
    for i, bit in enumerate(permutation):
        if (mask >> i) & 1:
            original |= 1 << bit
    return original
