"""Exact implicit hitting sets for minimum-size first-position tables."""

from collections import Counter
from random import Random

from spelling_cost import bits
from spelling_roots import polynomial, retain
from spelling_source import require


def entry_count(table, position):
    """Include classes with keys even if no query visits them."""
    return sum(1 << (part & table.optional).bit_count()
               for part in table.columns[position].values()
               if part & (table.optional | table.fixed))


def hit(clauses, weights, work):
    """Minimize total entries, then number of positions, for observed clauses."""
    # Recompute this dominance relation whenever new clauses arrive.
    support = dict.fromkeys(weights, 0)
    for k, clause in enumerate(sorted(clauses)):
        for bit in bits(clause):
            support[bit] |= 1 << k
    live = 0
    for bit in sorted(weights, key=lambda b: (weights[b], b)):
        work.charge("dominance", live.bit_count())
        if support[bit] and not any(support[bit] & ~support[j] == 0 for j in bits(live)):
            live |= bit
    reduced = []
    for row in sorted({c & live for c in clauses}, key=lambda m: (m.bit_count(), m)):
        require(row)
        work.charge("subset", len(reduced))
        if not any(q & row == q for q in reduced):
            reduced.append(row)

    def value(mask):
        return sum(weights[b] for b in bits(mask)), mask.bit_count(), mask

    memo = {(): 0}

    def search(rows):
        if rows in memo:
            return memo[rows]
        work.charge("cover_states", 1, 200_000)
        work.charge("cover_rows", len(rows), 2_000_000)
        best = None
        for bit in bits(rows[0]):
            work.charge("match", len(rows))
            tail = tuple(r for r in rows if not bit & r)
            candidate = bit | search(tail)
            if best is None or value(candidate) < value(best):
                best = candidate
        memo[rows] = best
        return best

    return search(tuple(reduced))


def difference(a, b):
    result = a.copy()
    for mask, cost in b.items():
        result[mask] = result.get(mask, 0) - cost
    return {m: v for m, v in result.items() if v}


def witness(query, free, active, work):
    """Find an assignment where every multilinear polynomial is positive."""
    work.charge("separation_states", 1, 200_000)
    work.charge("terms", sum(len(q)+1 for q in query))
    live = []
    zero = one = True
    for q in query:
        constant = q.get(0, 0)
        if constant + sum(v for m, v in q.items() if m and v > 0) <= 0:
            return None
        if constant + sum(v for m, v in q.items() if m and v < 0) > 0:
            continue
        zero &= constant > 0
        one &= sum(q.values()) > 0
        live.append(q)
    if zero:
        return active
    if one:
        return active | free

    weight = Counter()
    for q in live:
        for mask, cost in q.items():
            for bit in bits(mask):
                work.charge("votes", 1)
                weight[bit] += abs(cost)
    bit = max(weight, key=weight.get)
    require(bit & free)
    for on in (False, True):
        restricted = []
        for q in live:
            row = {m: c for m, c in q.items() if not bit & m}
            if on:
                for m, c in q.items():
                    if m & bit:
                        row[m ^ bit] = row.get(m ^ bit, 0) + c
            restricted.append({m: c for m, c in row.items() if c})
        found = witness(restricted, free ^ bit, active | bit if on else active, work)
        if found is not None:
            return found
    return None


def minimum_entries(table, work, *, prices=None):
    """Return an optimal menu. A work limit aborts the entire proof."""
    if not (table.fixed | table.optional):
        return []
    challengers = retain(table, work)
    if prices is None:
        prices = [entry_count(table, i) for i in range(table.n)]
    require(len(prices) == table.n and all(type(v) is int and v > 0 for v in prices))
    weights = {1 << i: v for i, v in enumerate(prices)}
    scores = {1 << i: polynomial(row, work) for i, row in enumerate(table.roots)}
    clauses = set()

    def observe(mask):
        if not (table.fixed | mask):
            return 0
        costs = []
        for row in table.roots:
            work.charge("score", len(row))
            costs.append(sum(values[mask & m] for m, values in row))
        opt = min(costs)
        winners = sum(1 << i for i, cost in enumerate(costs) if cost == opt)
        clauses.add(winners)
        return winners

    # Seeds affect search order only. Separation below checks all assignments.
    flags = table.optional
    for mask in (0, table.old & flags, table.new & flags, flags):
        observe(mask)
    rng = Random(463)
    for _ in range(32):
        observe(rng.getrandbits(flags.bit_length()) & flags)

    while True:
        selected = hit(clauses, weights, work)
        seen = selected
        for i in challengers:
            bit = 1 << i
            if seen & bit:
                continue
            work.charge("queries", 1)
            query = [difference(scores[j], scores[bit]) for j in bits(selected)]
            mask = witness(query, flags, 0, work)
            if mask is not None:
                work.charge("counterexamples", 1)
                clause = observe(mask)
                require(clause and not clause & selected)
                seen |= clause
        # On a successful pass the only skipped challengers were selected.
        if seen == selected:
            return [i for i in range(table.n) if selected >> i & 1]
