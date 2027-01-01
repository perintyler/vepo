def solve(n, factors, weights, origin):
    # Severity values encode P < U < F; combine factors with max.
    closing = [[] for _ in range(n)]
    live_after = [set() for _ in range(n)]
    severity = {'P': 0, 'U': 1, 'F': 2}
    initial = 0
    for scope, table in factors:
        if not scope:
            initial = max(initial, severity[table[0]])
            continue
        last = max(scope)
        closing[last].append((scope, table))
        for i in range(last):
            if i in scope:
                for t in range(i + 1, last + 1):
                    live_after[i].add(i)  # placeholder; replaced below
    # For each prefix i, retain exactly processed variables used by a factor
    # containing a variable greater than i.
    keep = [set() for _ in range(n)]
    for scope, table in factors:
        if scope:
            last = max(scope)
            for i in scope:
                if i < last:
                    for prefix in range(i, last):
                        keep[prefix].add(i)
    # Map (active assignment in sorted-bit order, accumulated severity) -> ways.
    active = []
    states = {((), initial): 1}
    for i in range(n):
        old = active
        now = old + [i]
        positions = {bit: j for j, bit in enumerate(now)}
        out = {}
        for (assignment, prior_sev), ways in states.items():
            for value in (0, 1):
                vals = assignment + (value,)
                sev = prior_sev
                for scope, table in closing[i]:
                    index = 0
                    for j, bit in enumerate(scope):
                        index |= vals[positions[bit]] << j
                    sev = max(sev, severity[table[index]])
                retained = tuple(vals[positions[b]] for b in sorted(keep[i]))
                key = (retained, sev)
                out[key] = out.get(key, 0) + ways
        active = sorted(keep[i])
        states = out
    counts = [0, 0, 0]
    for (assignment, sev), ways in states.items():
        counts[sev] += ways
    return tuple(counts)
