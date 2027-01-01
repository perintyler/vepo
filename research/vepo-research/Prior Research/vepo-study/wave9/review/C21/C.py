def order(n, signals, rules):
    remaining = set(range(n))
    prefix = set()
    result = []
    rows = [(scope, True) for scope, _ in rules] + [(scope, False) for scope, _, _ in signals]
    while remaining:
        best = None
        for bit in remaining:
            assigned = prefix | {bit}
            w = opened = 0
            for scope, is_rule in rows:
                have = sum(x in assigned for x in scope)
                if have and have < len(scope):
                    opened += 1
                    w += have if is_rule else 1
            key = (w, opened, bit)
            if best is None or key < best:
                best = key
        bit = best[2]
        result.append(bit)
        prefix.add(bit)
        remaining.remove(bit)
    return tuple(result)


def remap(permutation, signals, rules):
    position = {bit: i for i, bit in enumerate(permutation)}
    new_signals = [(tuple(position[x] for x in scope), cost, value)
                   for scope, cost, value in signals]
    new_rules = [(tuple(position[x] for x in scope), table)
                 for scope, table in rules]
    return new_signals, new_rules


def restore(permutation, mask):
    result = 0
    for i, bit in enumerate(permutation):
        if mask >> i & 1:
            result |= 1 << bit
    return result
