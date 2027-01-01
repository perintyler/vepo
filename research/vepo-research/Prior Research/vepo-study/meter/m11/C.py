def solve(n, factors, weights, origin):
    """Return the passing mask nearest to origin, with the specified tie breaks."""
    by_last = {}
    severity = {"P": 0, "U": 1, "F": 2}
    for scope, table in factors:
        last = max(scope) if scope else -1
        by_last.setdefault(last, []).append((scope, table))

    initial_sev = 0
    for scope, table in by_last.get(-1, ()):
        initial_sev = max(initial_sev, severity[table[0]])
    # Key: (encoded assignments on the current frontier, verdict severity).
    states = {(0, initial_sev): (0, 0, 0)}  # distance, utility, mask
    frontier = []
    for i in range(n):
        new_frontier = [j for j in range(i + 1)
                        if any(j in scope and max(scope) > i
                               for scope, _ in factors)]
        positions = {b: k for k, b in enumerate(frontier)}
        new_positions = {b: k for k, b in enumerate(new_frontier)}
        next_states = {}
        for (encoded, sev), (dist, utility, mask) in states.items():
            old_values = {b: (encoded >> k) & 1 for b, k in positions.items()}
            for bit in (0, 1):
                values = dict(old_values)
                values[i] = bit
                new_sev = sev
                for scope, table in by_last.get(i, ()):
                    index = sum(values[b] << k for k, b in enumerate(scope))
                    new_sev = max(new_sev, severity[table[index]])
                code = sum(values[b] << k for b, k in new_positions.items())
                cand = (dist + (bit != ((origin >> i) & 1)),
                        utility + (weights[i] if bit else 0),
                        mask | ((1 << i) if bit else 0))
                key = (code, new_sev)
                old = next_states.get(key)
                if old is None or (cand[0], -cand[1], cand[2]) < (old[0], -old[1], old[2]):
                    next_states[key] = cand
        states = next_states
        frontier = new_frontier

    best = None
    for (_, sev), cand in states.items():
        if sev == 0 and (best is None or
                         (cand[0], -cand[1], cand[2]) < (best[0], -best[1], best[2])):
            best = cand
    return None if best is None else best[2]
