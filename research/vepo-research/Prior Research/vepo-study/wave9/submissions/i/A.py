def compile_graph(n, signals, rules):
    """Compile factors into a layered, frontier-state graph."""
    rows = []
    constant = 'P'
    for scope, cost, value in signals:
        rows.append(('s', tuple(scope), cost, value, None))
    for scope, table in rules:
        scope = tuple(scope)
        if not scope:
            v = table[0]
            if 'F' in (constant, v):
                constant = 'F'
            elif 'U' in (constant, v):
                constant = 'U'
        else:
            rows.append(('r', scope, 0, 0, table))

    nonempty = []
    for typ, scope, cost, value, table in rows:
        if scope:
            pos = {b: j for j, b in enumerate(scope)}
            nonempty.append((typ, scope, cost, value, table, pos,
                             min(scope), max(scope)))

    layers = []
    states = [()]
    for i in range(n):
        before = [k for k, r in enumerate(nonempty) if r[6] < i <= r[7]]
        after = [k for k, r in enumerate(nonempty) if r[6] <= i < r[7]]
        before_ix = {k: j for j, k in enumerate(before)}
        dest_ids = {(): 0} if not after else {}
        edges = []
        for src, state in enumerate(states):
            for choice in (0, 1):
                vals = {}
                verdict, cost, value = 'P', 0, 0
                for k, r in enumerate(nonempty):
                    typ, scope, c, v, table, pos, lo, hi = r
                    old = state[before_ix[k]] if k in before_ix else 0
                    if i in pos:
                        if typ == 's':
                            old = old | choice
                        elif choice:
                            old |= 1 << pos[i]
                    if hi == i:
                        if typ == 's':
                            if old:
                                cost += c
                                value += v
                        else:
                            rv = table[old]
                            if rv == 'F' or (rv == 'U' and verdict == 'P'):
                                verdict = rv
                    elif lo <= i < hi:
                        vals[k] = old
                sig = tuple(vals[k] for k in after)
                if sig not in dest_ids:
                    dest_ids[sig] = len(dest_ids)
                dst = dest_ids[sig]
                edges.append((src, dst, choice, verdict, cost, value))
        layers.append(tuple(edges))
        states = [None] * len(dest_ids)
        for sig, ident in dest_ids.items():
            states[ident] = sig
    return (constant, tuple(layers))
