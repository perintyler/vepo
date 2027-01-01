def order(n, signals, rules):
    remaining, assigned, result = set(range(n)), set(), []
    while remaining:
        def score(bit):
            a = assigned | {bit}
            ors = [s for s, _ in rules if any(x in a for x in s) and any(x not in a for x in s)]
            oss = [s for s, _, _ in signals if any(x in a for x in s) and any(x not in a for x in s)]
            distinct = set()
            for s in ors:
                distinct.update(x for x in s if x in a)
            return len(distinct) + len(oss), len(ors) + len(oss), bit
        bit = min(remaining, key=score)
        result.append(bit)
        assigned.add(bit)
        remaining.remove(bit)
    return tuple(result)

def remap(permutation, signals, rules):
    pos = {old: new for new, old in enumerate(permutation)}
    return ([(tuple(pos[x] for x in s), c, v) for s, c, v in signals],
            [(tuple(pos[x] for x in s), t) for s, t in rules])

def restore(permutation, mask):
    result = 0
    for new, old in enumerate(permutation):
        if mask >> new & 1:
            result |= 1 << old
    return result
