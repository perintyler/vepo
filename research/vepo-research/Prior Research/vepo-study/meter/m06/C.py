def solve(n, factors, weights, origin):
    """Return the passing mask nearest origin, then best utility, then least mask."""
    by_end = [[] for _ in range(n)]
    for scope, table in factors:
        if not scope:
            if table[0] != 'P':
                return None
        else:
            by_end[max(scope)].append((scope, table))

    # Keep assignments for processed variables used by a factor reaching forward.
    active = ()
    dp = {(): (0, 0, 0)}  # distance, negative utility, mask
    for i in range(n):
        old_pos = {v: j for j, v in enumerate(active)}
        combined_vars = active + (i,)
        active_next = tuple(v for v in combined_vars
                            if any(v in scope and max(scope) > i
                                   for scope, _ in factors if scope))
        nxt = {}
        for key, score in dp.items():
            for bit in (0, 1):
                ok = True
                for scope, table in by_end[i]:
                    index = 0
                    for j, v in enumerate(scope):
                        value = bit if v == i else key[old_pos[v]]
                        index |= value << j
                    if table[index] != 'P':
                        ok = False
                        break
                if not ok:
                    continue
                d, neg_u, mask = score
                cand = (d + (bit != ((origin >> i) & 1)),
                        neg_u - bit * weights[i], mask | (bit << i))
                out = tuple(combined_vars[(old_pos[v] if v != i else len(active))]
                            for v in active_next)
                prev = nxt.get(out)
                if prev is None or cand < prev:
                    nxt[out] = cand
        dp = nxt
        active = active_next
        if not dp:
            return None
    best = min(dp.values()) if dp else None
    return None if best is None else best[2]
