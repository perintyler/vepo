def solve(n, factors, weights, origin):
    """Count passing assignments marginally for each selected bit."""
    ending = [[] for _ in range(n)]
    for scope, table in factors:
        if not scope:
            if table[0] != 'P':
                return (0,) * n
        else:
            ending[max(scope)].append((scope, table))
    # Boundary after step i: processed variables still used by a later factor.
    last = [-1] * n
    for scope, _ in factors:
        for b in scope:
            last[b] = max(last[b], max(scope))
    live = [b for b in range(n) if last[b] > -1 and b <= last[b]]
    # dp maps assignments to the live boundary to (path count, bit marginals).
    dp = {(): (1, (0,) * n)}
    before = []
    for i in range(n):
        before.append(tuple(b for b in live if b < i))
        after = tuple(b for b in live if b <= i and last[b] > i)
        prevbits = before[-1]
        nxt = {}
        for key, (count, marg) in dp.items():
            values = dict(zip(prevbits, key))
            for bit in (0, 1):
                values[i] = bit
                ok = True
                for scope, table in ending[i]:
                    idx = sum(values[b] << j for j, b in enumerate(scope))
                    if table[idx] != 'P':
                        ok = False
                        break
                if not ok:
                    continue
                nk = tuple(values[b] for b in after)
                old = nxt.get(nk)
                if old is None:
                    nm = list(marg)
                    if bit:
                        nm[i] += count
                    nxt[nk] = (count, tuple(nm))
                else:
                    oc, om = old
                    nm = [a + b for a, b in zip(om, marg)]
                    if bit:
                        nm[i] += count
                    nxt[nk] = (oc + count, tuple(nm))
        dp = nxt
        if not dp:
            return (0,) * n
    result = [0] * n
    for _, marg in dp.values():
        for i, value in enumerate(marg):
            result[i] += value
    return tuple(result)
