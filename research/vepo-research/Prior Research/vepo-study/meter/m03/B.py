def solve(n, factors, weights, origin):
    """Return the highest-utility passing mask, breaking ties by smallest mask."""
    ending = [[] for _ in range(n)]
    for scope, table in factors:
        if not scope:
            if table[0] != "P":
                return None
        else:
            ending[max(scope)].append((scope, table))

    # Live bits after each prefix are exactly the processed variables that
    # still occur in a factor with an unprocessed variable.
    live = [[] for _ in range(n)]
    for i in range(n):
        live[i] = [b for b in range(i + 1)
                   if any(b in scope and max(scope) > i for scope, _ in factors)]

    dp = {(): (0, 0)}
    before = []
    for i in range(n):
        after = live[i]
        candidates = {}
        for state, (utility, mask) in dp.items():
            values = dict(zip(before, state))
            for bit in (0, 1):
                values[i] = bit
                ok = True
                for scope, table in ending[i]:
                    index = sum(values[b] << j for j, b in enumerate(scope))
                    if table[index] != "P":
                        ok = False
                        break
                if not ok:
                    continue
                new_mask = mask | ((1 << i) if bit else 0)
                new_utility = utility + (weights[i] if bit else 0)
                key = tuple(values[b] for b in after)
                old = candidates.get(key)
                if old is None or new_utility > old[0] or (new_utility == old[0] and new_mask < old[1]):
                    candidates[key] = (new_utility, new_mask)
        dp = candidates
        before = after
    result = dp.get(())
    return None if result is None else result[1]
