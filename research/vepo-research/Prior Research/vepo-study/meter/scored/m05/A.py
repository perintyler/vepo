def solve(n, factors, weights, origin):
    total = 1 << n
    ends = [[] for _ in range(n)]
    last = list(range(n))
    allow_passing = True
    for scope, table in factors:
        if not scope:
            if table == "F":
                return (0, 0, total)
            if table == "U":
                allow_passing = False
            continue
        end = max(scope)
        ends[end].append((scope, table))
        for bit in scope:
            last[bit] = max(last[bit], end)

    forget = [0] * n
    for bit, end in enumerate(last):
        forget[end] |= 1 << bit

    # Each live assignment carries passing and non-failing prefix counts.
    counts = {0: (int(allow_passing), 1)}
    for bit, checks in enumerate(ends):
        next_counts = {}
        select = 1 << bit
        keep = ~forget[bit]
        for state, (passing, non_failing) in counts.items():
            for choice in (state, state | select):
                is_passing = True
                for scope, table in checks:
                    index = sum(
                        ((choice >> member) & 1) << position
                        for position, member in enumerate(scope)
                    )
                    verdict = table[index]
                    if verdict == "F":
                        break
                    if verdict == "U":
                        is_passing = False
                else:
                    key = choice & keep
                    old_passing, old_non_failing = next_counts.get(key, (0, 0))
                    next_counts[key] = (
                        old_passing + (passing if is_passing else 0),
                        old_non_failing + non_failing,
                    )
        counts = next_counts

    passing, non_failing = counts.get(0, (0, 0))
    return (passing, non_failing - passing, total - non_failing)
