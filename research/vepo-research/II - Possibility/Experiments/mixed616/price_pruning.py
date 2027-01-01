"""Price simplification by packed unit proofs on signed physical variables."""

from collections import defaultdict, deque

from attached_rules import TRUE


def refuted(clauses, assumptions, work):
    """One bit per assumption set. A false result is inconclusive."""
    count = len(assumptions)
    if not count:
        return []
    live = (1 << count) - 1
    lanes = (count+63)//64
    known = defaultdict(int)
    known[TRUE] = live
    for i, units in enumerate(assumptions):
        for t in units:
            known[t] |= 1 << i
    bad = 0
    for t in list(known):
        bad |= known[t] & known[-t]

    watch = defaultdict(list)
    for j, row in enumerate(clauses):
        for t in row:
            watch[-t].append(j)
    pending = deque(range(len(clauses)))
    queued = set(pending)
    while pending:
        j = pending.popleft()
        queued.remove(j)
        row = clauses[j]
        work.charge("lanes", len(row)*lanes)
        # For each literal, intersect the falsified prefix and suffix.
        prefix = [live ^ bad]
        for t in row:
            prefix.append(prefix[-1] & known[-t])
        bad |= prefix.pop()
        suffix = live ^ bad
        for t, left in zip(reversed(row), reversed(prefix), strict=True):
            new = left & suffix & ~known[t]
            suffix &= known[-t]
            if new:
                bad |= new & known[-t]
                known[t] |= new
                for k in watch[t]:
                    if k not in queued:
                        pending.append(k)
                        queued.add(k)
    return [bool(bad >> i & 1) for i in range(count)]


def simplify_prices(clauses, pairs, work):
    """Delete proved consequences and shorten equivalent conjunctions."""
    unique = {tuple(sorted(set(row))) for row in clauses}
    rows = sorted(unique, key=lambda r: (len(r), r), reverse=True)
    kept = []
    for k in range(0, len(rows), 128):
        batch = rows[k:k+128]
        assumptions = [tuple(-t for t in c) for c in batch]
        # Never allow simultaneous deletions to justify one another.
        redundant = refuted(kept + rows[k+128:], assumptions, work)
        kept.extend(c for c, skip in zip(batch, redundant, strict=True) if not skip)
    left = refuted(kept, [(a, -b) for a, b in pairs], work)
    right = refuted(kept, [(-a, b) for a, b in pairs], work)
    absent = refuted(kept, pairs, work)
    terms = []
    for (a, b), first, second, never in zip(pairs, left, right, absent, strict=True):
        if never:
            terms.append((-TRUE,))
        elif first:
            terms.append((a,))
        elif second:
            terms.append((b,))
        else:
            terms.append((a, b))
    work.update(unique=len(unique), kept=len(kept), unary=sum(len(r) == 1 for r in terms))
    return kept, terms
