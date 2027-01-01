"""Parallel unit consequences and universal clause checks for caller selection."""

from collections import defaultdict, deque

from attached_rules import TRUE
from migration_check import require


PAY = 10000
BASE = 20000


def propagate(chunks, cases, rows, work):
    """One bit per independent case. A derived sign needs all other literals false."""
    n = len(cases)
    require(0 < n <= 16384)
    lanes = (n + 63) // 64
    full = (1 << n) - 1
    masks = defaultdict(int)
    pending = deque()
    queued = set()
    watch = defaultdict(list)

    def add(t, mask):
        if mask & ~masks[t]:
            require(not masks[-t] & mask)
            masks[t] |= mask
            if t not in queued:
                queued.add(t)
                pending.append(t)

    add(TRUE, full)
    for i, selected in enumerate(cases):
        for j in selected:
            for t in chunks[j][2:4]:
                add(t, 1 << i)
    for row in rows:
        if TRUE in row:
            continue
        clause = sorted(set(row) - {-TRUE})
        require(clause)
        work.charge("pairs", len(clause)**2)
        if len(clause) == 1:
            add(clause[0], full)
        else:
            for t in clause:
                needs = tuple(-i for i in clause if i != t)
                for j in needs:
                    watch[j].append((needs, t))

    while pending:
        i = pending.popleft()
        queued.remove(i)
        for needs, t in watch[i]:
            work.charge("lanes", lanes * (len(needs) + 1))
            mask = masks[i]
            for j in needs:
                mask &= masks[j]
            if mask:
                add(t, mask)
    return {i: m for i, m in masks.items() if m}


def obstructions(rows, reference, owners, choices, flips, allowed, n, work):
    """Return hyperedges of triggers that together can falsify a clause.

    Each obstruction is a tuple of bit masks. An input domain must miss at
    least one mask in each tuple. A whole block may guarantee a clause even
    when none of its individual literals is constant.
    """
    result = set()
    for clause in rows:
        hits = []
        forbid = 0
        local = defaultdict(list)
        for t in clause:
            i = abs(t)
            if i in owners:
                local[owners[i]].append(t)
            elif reference[i] == (t > 0):
                hits.append(flips.get(i, 0))
            else:
                forbid |= flips.get(i, 0)
        mask = ((1 << n) - 1) & ~forbid
        if any(not (h & mask) for h in hits):
            continue

        candidates = {mask}
        for k, literals in local.items():
            work.charge("local_tests", len(literals) * len(choices[k]))
            failed = set()
            for patch, usable in zip(choices[k], allowed[k], strict=True):
                if not any((reference[abs(t)] ^ (abs(t) in patch)) == (t > 0)
                           for t in literals):
                    failed.add(usable)
            work.charge("intersections", len(failed) * len(candidates), 400000)
            candidates = {a & b for a in candidates for b in failed
                          if all(h & a & b for h in hits)}
            if not candidates:
                break
        for mask in candidates:
            require(hits)
            result.add(tuple(sorted({h & mask for h in hits})))
    return sorted(result)


def compatible(domain, failures):
    """Keep every singly admissible request, then require simultaneous safety."""
    blocked = 0
    for row in failures:
        common = (1 << len(domain)) - 1
        for mask in row:
            common &= mask
        blocked |= common
    keep = ((1 << len(domain)) - 1) & ~blocked
    require(all(any(not h & keep for h in row) for row in failures))
    return {j for i, j in enumerate(domain) if (keep >> i) & 1}


def coverage(table, inputs):
    """Complement Möbius transform. Each local table contains (increment, mask)."""
    require(0 < len(inputs) <= 14 and len(table) == 1 << len(inputs))
    require(table[0] == (0, 0))
    full = len(table) - 1
    values = [table[full][0] - table[full ^ s][0] for s in range(full + 1)]
    for i in range(len(inputs)):
        bit = 1 << i
        for s in range(full + 1):
            if s & bit:
                values[s] -= values[s ^ bit]
    require(all(v >= 0 for v in values))
    terms = {s: v for s, v in enumerate(values) if v}
    require(all(sum(v for mask, v in terms.items() if s & mask) == table[s][0]
                for s in range(full + 1)))
    return {frozenset(j for i, j in enumerate(inputs) if s >> i & 1): v
            for s, v in terms.items()}
