def solve(n, factors, weights, origin):
    endings = [[] for _ in range(n)]
    last_use = list(range(n))
    initial = "P"
    total = 1 << n
    for scope, table in factors:
        if not scope:
            if table == "F":
                return 0, 0, total
            if table == "U":
                initial = "U"
            continue
        end = max(scope)
        endings[end].append((tuple(1 << bit for bit in scope), table))
        for bit in scope:
            last_use[bit] = max(last_use[bit], end)

    expires = [0] * n
    for bit, end in enumerate(last_use):
        expires[end] |= 1 << bit

    counts = {0: (1, 0) if initial == "P" else (0, 1)}
    live = 0
    for bit, checks in enumerate(endings):
        bit_mask = 1 << bit
        live = (live | bit_mask) & ~expires[bit]
        next_counts = {}
        for prefix, (passes, unknowns) in counts.items():
            for choice in (prefix, prefix | bit_mask):
                has_unknown = False
                for scope_masks, table in checks:
                    index = 0
                    for position, mask in enumerate(scope_masks):
                        if choice & mask:
                            index |= 1 << position
                    verdict = table[index]
                    if verdict == "F":
                        break
                    if verdict == "U":
                        has_unknown = True
                else:
                    key = choice & live
                    old_passes, old_unknowns = next_counts.get(key, (0, 0))
                    if has_unknown:
                        next_counts[key] = (old_passes, old_unknowns + passes + unknowns)
                    else:
                        next_counts[key] = (old_passes + passes, old_unknowns + unknowns)
        counts = next_counts

    passes, unknowns = counts.get(0, (0, 0))
    return passes, unknowns, total - passes - unknowns
