def _verdict(a, b):
    return 'F' if 'F' in (a, b) else ('U' if 'U' in (a, b) else 'P')

def compile_graph(n, signals, rules):
    constant = 'P'
    for scope, table in rules:
        if not scope:
            constant = _verdict(constant, table[0])
    rows = [('s', s, c, v) for s, c, v in signals if s]
    rows += [('r', s, t) for s, t in rules if s]
    opens, closes = [[] for _ in range(n)], [[] for _ in range(n)]
    for j, row in enumerate(rows):
        opens[min(row[1])].append(j)
        closes[max(row[1])].append(j)
    active, states, layers = [], {(): 0}, []
    for i in range(n):
        next_active = [j for j, r in enumerate(rows) if min(r[1]) <= i < max(r[1])]
        ids, edges = {}, []
        for key, src in states.items():
            vals = dict(zip(active, key))
            for choice in (0, 1):
                cur = vals.copy()
                for j in opens[i]:
                    cur[j] = 0
                for j in active + opens[i]:
                    scope = rows[j][1]
                    if i in scope and choice:
                        cur[j] |= 1 << scope.index(i)
                ev, ec, vv = 'P', 0, 0
                for j in closes[i]:
                    row = rows[j]
                    ix = cur.get(j, 0)
                    if row[0] == 'r':
                        ev = _verdict(ev, row[2][ix])
                    elif ix:
                        ec += row[2]
                        vv += row[3]
                nk = tuple(cur[j] for j in next_active)
                if nk not in ids:
                    ids[nk] = len(ids)
                edges.append((src, ids[nk], choice, ev, ec, vv))
        layers.append(tuple(edges))
        states, active = ids, next_active
    return constant, tuple(layers)
