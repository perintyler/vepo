def solve(n, factors, weights, origin):
    """Return the best passing mask, keeping one prefix per frontier state."""
    ending = [[] for _ in range(n)]
    last_use = list(range(n))
    for scope, table in factors:
        if not scope:
            if table != "P":
                return None
            continue
        end = max(scope)
        ending[end].append((tuple(1 << i for i in scope), table))
        for i in scope:
            last_use[i] = max(last_use[i], end)

    expires = [0] * n
    for i, end in enumerate(last_use):
        expires[end] |= 1 << i

    states = {0: (0, 0, 0)}
    keep = 0
    for i in range(n):
        bit = 1 << i
        keep = (keep | bit) & ~expires[i]
        following = {}
        for frontier, rank in states.items():
            for chosen in (0, bit):
                candidate = frontier | chosen
                # A factor is evaluated when its last bit is assigned.
                for scope, table in ending[i]:
                    index = sum(1 << j for j, b in enumerate(scope) if candidate & b)
                    if table[index] != "P":
                        break
                else:
                    key = candidate & keep
                    new_rank = (
                        rank[0] + (chosen != (origin & bit)),
                        rank[1] - (weights[i] if chosen else 0),
                        rank[2] | chosen,
                    )
                    old_rank = following.get(key)
                    if old_rank is None or new_rank < old_rank:
                        following[key] = new_rank
        if not following:
            return None
        states = following

    return states[0][-1]
