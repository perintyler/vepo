"""Explain a mask and the effect of each single-choice removal."""


def explain(n, signals, rules, mask):
    cost = value = 0
    cost_saved = [0] * n
    value_lost = [0] * n
    for scope, row_cost, row_value in signals:
        sole_member = None
        for bit in scope:
            if mask & (1 << bit):
                if sole_member is not None:
                    cost += row_cost
                    value += row_value
                    break
                sole_member = bit
        else:
            if sole_member is not None:
                cost += row_cost
                value += row_value
                cost_saved[sole_member] += row_cost
                value_lost[sole_member] += row_value

    failures = unknowns = 0
    failure_changes = [0] * n
    unknown_changes = [0] * n
    for scope, table in rules:
        index = 0
        selected = []
        for position, bit in enumerate(scope):
            if mask & (1 << bit):
                weight = 1 << position
                index |= weight
                selected.append((bit, weight))

        original = table[index]
        failed = original == "F"
        unknown = original == "U"
        failures += failed
        unknowns += unknown
        for bit, weight in selected:
            changed = table[index ^ weight]
            failure_changes[bit] += (changed == "F") - failed
            unknown_changes[bit] += (changed == "U") - unknown

    lost = []
    for bit in range(n):
        if not mask & (1 << bit):
            lost.append(None)
            continue
        remaining_failures = failures + failure_changes[bit]
        remaining_unknowns = unknowns + unknown_changes[bit]
        verdict = "F" if remaining_failures else "U" if remaining_unknowns else "P"
        lost.append((verdict, cost_saved[bit], value_lost[bit]))

    verdict = "F" if failures else "U" if unknowns else "P"
    return verdict, cost, value, tuple(lost)
