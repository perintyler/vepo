def order(n, signals, rules):
    rows = [(tuple(s), True) for s, _ in rules] + [(tuple(s), False) for s, _, _ in signals]
    remaining = set(range(n))
    assigned = set()
    result = []
    while remaining:
        best = None
        for bit in remaining:
            a = assigned | {bit}
            r = remaining - {bit}
            open_rows = [scope for scope, _ in rows
                         if any(x in a for x in scope) and any(x in r for x in scope)]
            rule_bits = {x for scope, is_rule in rows if is_rule and
                         any(x in a for x in scope) and any(x in r for x in scope)
                         for x in scope if x in a}
            key = (len(rule_bits) + sum(1 for scope, is_rule in rows
                                       if not is_rule and any(x in a for x in scope)
                                       and any(x in r for x in scope)),
                   len(open_rows), bit)
            if best is None or key < best[0]:
                best = (key, bit)
        bit = best[1]
        result.append(bit)
        assigned.add(bit)
        remaining.remove(bit)
    return tuple(result)


def remap(permutation, signals, rules):
    pos = {old: new for new, old in enumerate(permutation)}
    return ([(tuple(pos[x] for x in scope), cost, value) for scope, cost, value in signals],
            [(tuple(pos[x] for x in scope), table) for scope, table in rules])


def restore(permutation, mask):
    result = 0
    for new, old in enumerate(permutation):
        if mask >> new & 1:
            result |= 1 << old
    return result
