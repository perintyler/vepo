def order(n, signals, rules):
    """Choose each next bit by the resulting greedy cut score."""
    signal_masks = [sum(1 << bit for bit in scope) for scope, _, _ in signals]
    rule_masks = [sum(1 << bit for bit in scope) for scope, _ in rules]

    def score(bit):
        proposed = assigned | (1 << bit)
        open_signals = sum(
            0 < (proposed & scope) < scope for scope in signal_masks
        )
        rule_bits = 0
        open_rules = 0
        for scope in rule_masks:
            members = proposed & scope
            if 0 < members < scope:
                rule_bits |= members
                open_rules += 1
        return rule_bits.bit_count() + open_signals, open_rules + open_signals, bit

    assigned = 0
    remaining = set(range(n))
    permutation = []
    while remaining:
        bit = min(remaining, key=score)
        remaining.remove(bit)
        assigned |= 1 << bit
        permutation.append(bit)
    return tuple(permutation)


def remap(permutation, signals, rules):
    position = {bit: index for index, bit in enumerate(permutation)}
    new_signals = [
        (tuple(position[bit] for bit in scope), cost, value)
        for scope, cost, value in signals
    ]
    new_rules = [
        (tuple(position[bit] for bit in scope), table)
        for scope, table in rules
    ]
    return new_signals, new_rules


def restore(permutation, mask):
    return sum(1 << bit for index, bit in enumerate(permutation) if mask >> index & 1)
