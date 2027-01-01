def _schedule(n, factors):
    """Group factors by their final bit and record when each bit can be dropped."""
    groups = [[] for _ in range(n)]
    last = list(range(n))
    constants = []
    for scope, table in factors:
        if not scope:
            constants.append(table[0])
            continue
        end = max(scope)
        groups[end].append((scope, table))
        for bit in scope:
            last[bit] = max(last[bit], end)

    expires = [0] * n
    for bit, end in enumerate(last):
        expires[end] |= 1 << bit

    stages = []
    keep = 0
    for bit, group in enumerate(groups):
        select = 1 << bit
        keep = (keep | select) & ~expires[bit]
        stages.append((select, keep, group))
    return constants, stages


def _value(mask, scope, table):
    index = sum(((mask >> bit) & 1) << position
                for position, bit in enumerate(scope))
    return table[index]


def _passes(mask, group):
    return all(_value(mask, scope, table) == "P" for scope, table in group)


def solve(n, factors, weights, origin):
    constants, stages = _schedule(n, factors)
    if any(value != "P" for value in constants):
        return (0,) * n

    counts = {0: 1}
    layers = []
    for select, keep, group in stages:
        next_counts = {}
        transitions = []
        for prefix, count in counts.items():
            for selected in (False, True):
                assigned = prefix | (select * selected)
                if _passes(assigned, group):
                    state = assigned & keep
                    next_counts[state] = next_counts.get(state, 0) + count
                    transitions.append((prefix, state, selected, count))
        if not next_counts:
            return (0,) * n
        layers.append(transitions)
        counts = next_counts

    result = []
    suffix_counts = {0: 1}
    for transitions in reversed(layers):
        previous_counts = {}
        selected_count = 0
        for prefix, state, selected, prefix_count in transitions:
            suffix_count = suffix_counts.get(state, 0)
            previous_counts[prefix] = previous_counts.get(prefix, 0) + suffix_count
            if selected:
                selected_count += prefix_count * suffix_count
        result.append(selected_count)
        suffix_counts = previous_counts
    return tuple(reversed(result))
