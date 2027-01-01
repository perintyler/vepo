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
        return None

    def increments(select):
        wanted = int(bool(origin & select))
        weight = weights[select.bit_length() - 1]
        return ((-wanted, 0, 0), (wanted - 1, weight, -select))

    scores = {0: (0, 0, 0)}
    for select, keep, group in stages:
        next_scores = {}
        for prefix, score in scores.items():
            for selected, increment in enumerate(increments(select)):
                assigned = prefix | (select * selected)
                if not _passes(assigned, group):
                    continue
                state = assigned & keep
                candidate = tuple(a + b for a, b in zip(score, increment))
                previous = next_scores.get(state)
                if previous is None or candidate > previous:
                    next_scores[state] = candidate
        if not next_scores:
            return None
        scores = next_scores
    return -scores[0][-1]
