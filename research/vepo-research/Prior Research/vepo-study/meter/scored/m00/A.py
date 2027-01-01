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


def solve(n, factors, weights, origin):
    constants, stages = _schedule(n, factors)
    severity = {"P": 0, "U": 1, "F": 2}
    initial = max((severity[value] for value in constants), default=0)
    counts = {0: [int(initial == level) for level in range(3)]}

    for select, keep, group in stages:
        next_counts = {}
        for prefix, group_counts in counts.items():
            for assigned in (prefix, prefix | select):
                level = 0
                for scope, table in group:
                    level = max(level, severity[_value(assigned, scope, table)])
                    if level == 2:
                        break
                state = assigned & keep
                totals = next_counts.setdefault(state, [0, 0, 0])
                for prior, count in enumerate(group_counts):
                    totals[max(prior, level)] += count
        counts = next_counts
    return tuple(counts[0])
