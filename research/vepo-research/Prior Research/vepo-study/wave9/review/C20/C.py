def order(n, signals, rules):
    """Choose the next bit by the width and open row count of its cut."""
    signal_masks = [sum(1 << bit for bit in scope) for scope, _, _ in signals
                    if len(scope) > 1]
    rule_masks = [sum(1 << bit for bit in scope) for scope, _ in rules
                  if len(scope) > 1]
    permutation = []
    assigned = 0
    remaining = list(range(n))
    while remaining:
        best_score = None
        for bit in remaining:
            proposed = assigned | (1 << bit)
            rule_bits = 0
            open_rules = 0
            for scope in rule_masks:
                inside = scope & proposed
                if inside and inside != scope:
                    rule_bits |= inside
                    open_rules += 1

            open_signals = 0
            for scope in signal_masks:
                inside = scope & proposed
                if inside and inside != scope:
                    open_signals += 1

            score = (rule_bits.bit_count() + open_signals,
                     open_rules + open_signals, bit)
            if best_score is None or score < best_score:
                best_score = score

        bit = best_score[2]
        assigned |= 1 << bit
        permutation.append(bit)
        remaining.remove(bit)

    return tuple(permutation)


def remap(permutation, signals, rules):
    """Relabel each scope member with its position in the permutation."""
    positions = {bit: i for i, bit in enumerate(permutation)}
    new_signals = [(tuple(positions[bit] for bit in scope), cost, value)
                   for scope, cost, value in signals]
    new_rules = [(tuple(positions[bit] for bit in scope), table)
                 for scope, table in rules]
    return new_signals, new_rules


def restore(permutation, mask):
    """Relabel each selected position with its original bit index."""
    return sum(1 << bit for i, bit in enumerate(permutation) if mask & (1 << i))
