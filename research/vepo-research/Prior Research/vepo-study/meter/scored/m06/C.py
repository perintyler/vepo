def solve(n, factors, weights, origin):
    """Return the passing mask nearest origin, then best utility, then least mask."""
    by_end = [[] for _ in range(n)]
    for scope, table in factors:
        if not scope:
            if table[0] != 'P':
                return None
        else:
            by_end[max(scope)].append((scope, table))

    # The key holds assignments only for processed variables needed by a later factor.
    active = ()
    dp = {(): (0, 0, 0)}  # distance, negative utility, mask
    for i in range(n):
        old_pos = {v: j for j, v in enumerate(active)}
        active_next = tuple(v for v in active + (i,)
                            if any(v in scope and max(scope) > i
                                   for fs, _ in by_end for scope in (fs,)))
        # Factors ending here depend only on active prior bits and i.
        ending = by_end[i]
        nxt = {}
        for key, score in dp.items():
            for bit in (0, 1):
                ok = True
                for scope, table in ending:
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
                combined = key + (bit,)
                out = tuple(combined[(old_pos[v] if v in old_pos else len(active))]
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
