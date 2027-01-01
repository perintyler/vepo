def verify(down, first, H, witness):
    n = len(down)
    bits = tuple(1 << job for job in range(n))
    all_jobs = (1 << n) - 1
    pred = tuple(mask ^ bit for mask, bit in zip(down, bits))

    if type(witness) is not tuple or not witness:
        return False

    for edge in witness:
        if type(edge) is not tuple or len(edge) != 2:
            return False
        p, c = edge
        if type(p) is not int or type(c) is not int:
            return False
        if not (0 <= p < n and 0 <= c < n):
            return False
        if not (first & bits[p]) or (first & bits[c]):
            return False
        if not (pred[c] & bits[p]):
            return False
        if any(
            (pred[c] & bits[k]) and (pred[k] & bits[p])
            for k in range(n)
        ):
            return False

    bridges = [
        (a, b)
        for a in range(n)
        if first & bits[a]
        for b in range(n)
        if not (first & bits[b]) and (pred[b] & bits[a])
    ]

    def feasible(p, a, b, c):
        required = list(pred)
        if p != a:
            required[a] |= bits[p]
        if b != c:
            required[c] |= bits[b]

        remaining = all_jobs
        for _ in range(min(H, n)):
            ready = 0
            for job, bit in enumerate(bits):
                if (remaining & bit) and not (required[job] & remaining):
                    ready |= bit
            if not ready:
                break
            remaining ^= ready
            if not remaining:
                return True
        return not remaining

    for earlier, (_, c) in enumerate(witness):
        for later in range(earlier + 1, len(witness)):
            p = witness[later][0]
            if any(feasible(p, a, b, c) for a, b in bridges):
                return False
    return True
