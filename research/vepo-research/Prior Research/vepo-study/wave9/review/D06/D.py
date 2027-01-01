"""Explain a selected portfolio and the effect of removing each choice."""


def _verdict(failures, uncertainties):
    if failures:
        return "F"
    if uncertainties:
        return "U"
    return "P"


def explain(n, signals, rules, mask):
    selected = [bool(mask & (1 << bit)) for bit in range(n)]
    cost = value = 0
    costs_saved = [0] * n
    values_lost = [0] * n
    for scope, signal_cost, signal_value in signals:
        sole_member = None
        for bit in scope:
            if selected[bit]:
                if sole_member is not None:
                    cost += signal_cost
                    value += signal_value
                    break
                sole_member = bit
        else:
            if sole_member is not None:
                cost += signal_cost
                value += signal_value
                costs_saved[sole_member] += signal_cost
                values_lost[sole_member] += signal_value

    failures = uncertainties = 0
    failure_changes = [0] * n
    uncertainty_changes = [0] * n
    for scope, table in rules:
        index = 0
        selected_members = []
        for position, bit in enumerate(scope):
            if selected[bit]:
                table_bit = 1 << position
                index |= table_bit
                selected_members.append((bit, table_bit))
        before = table[index]
        failed = before == "F"
        uncertain = before == "U"
        failures += failed
        uncertainties += uncertain
        for bit, table_bit in selected_members:
            after = table[index ^ table_bit]
            failure_changes[bit] += (after == "F") - failed
            uncertainty_changes[bit] += (after == "U") - uncertain

    lost = tuple(
        (
            _verdict(failures + failure_changes[bit], uncertainties + uncertainty_changes[bit]),
            costs_saved[bit],
            values_lost[bit],
        ) if is_selected else None
        for bit, is_selected in enumerate(selected)
    )
    return _verdict(failures, uncertainties), cost, value, lost
