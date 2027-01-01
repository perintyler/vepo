"""Root-parameterized shortest scripts for exact guarded tree functions."""

from collections import deque
from dataclasses import dataclass

from guards import Guard, Leaf, compile_edits, delete, move, prefixes, put


@dataclass(frozen=True)
class Minimum:
    atoms: tuple
    events: int
    orders: int
    matchings: int


def _blocks(remaining):
    if not remaining:
        yield ()
        return
    for a in sorted(remaining):
        for rest in _blocks(remaining-{a}):
            yield ((a,),)+rest
        if a[0] == 0:
            for b in sorted(remaining):
                if b[0] == 1:
                    for rest in _blocks(remaining-{a,b}):
                        yield ((a,b),)+rest


def _match(left, right, legal):
    pairs, targets = {}, {}
    for start in left:
        queue, seen = deque([start]), {}
        while queue:
            u = queue.popleft()
            for v in right:
                if v in seen or not legal(u, v):
                    continue
                seen[v] = u
                if v in pairs:
                    queue.append(pairs[v])
                    continue
                while v is not None:
                    u = seen[v]
                    pairs[v], targets[u], v = u, v, targets.get(u)
                queue.clear()
                break
    return tuple((u, v) for v, u in pairs.items())


def minimum(plan, scratch):
    """Input is a canonical nonzero exact Plan and an available typed constant."""
    roots = set(plan.roots)
    values = {(side, p): v for side, row in enumerate((plan.inputs, plan.outputs))
              for p, v in row}
    if not all(isinstance(v, Leaf) for v in (*values.values(), scratch)):
        raise ValueError("exact plans only")
    labels = list(dict.fromkeys([*values.values(), scratch]))
    temp = roots-{p for side, p in values}
    for p in sorted(temp):
        values[0, p] = values[1, p] = None
    boundary = {a for a in values if a[1] in roots}
    interior = {a: next(q for q in prefixes(a[1]) if q in roots)
                for a in values if a not in boundary}
    fixed = {a: v for a, v in values.items() if v is not None}
    best = None
    orders = searches = 0
    for blocks in _blocks(boundary):
        pos = {a: i for i, b in enumerate(blocks) for a in b}
        if any(pos[1, p] >= pos[0, p] if p in temp else
               pos.get((0, p), -1) > pos.get((1, p), len(blocks)) for p in roots):
            continue
        orders += 1
        forced = [b for b in blocks if len(b) == 2]
        single = [b[0] for b in blocks if len(b) == 1]
        # Equate values only on root-to-root moves and temporary occupancies.
        groups = {a: a for a in boundary}
        links = [((0, p), (1, p)) for p in temp]
        links.extend((a, b) for a, b in forced if a[1] != b[1])
        for a, b in links:
            x, y = groups[a], groups[b]
            groups = {e: (x if g == y else g) for e, g in groups.items()}
        known = {groups[a]: fixed[a] for a in boundary if a in fixed}
        if any(fixed[a] != known[groups[a]] for a in boundary if a in fixed):
            continue
        free = {g: 1 << i for i, g in enumerate(sorted(set(groups.values())-known.keys()))}
        all_bits = (1 << len(free))-1

        def legal(a, b):
            if a in pos and b in pos:
                return False
            if a in pos:
                return pos[a] >= pos[0, interior[b]]
            if b in pos:
                return pos[b] <= pos[1, interior[a]]
            return pos[0, interior[b]] < pos[1, interior[a]]

        # At one value, only unpaired root events and interior slots are free.
        # Allocate disjoint groups of unknown root labels among values.
        dp = {0: ((), {})}
        for v in labels:
            choices = []
            for bits in range(all_bits+1):
                events = [a for a in interior if fixed[a] == v]
                events += [a for a in single if known.get(groups[a]) == v or
                           free.get(groups[a], 0) & bits]
                pairs = _match([a for a in events if a[0] == 0],
                               [a for a in events if a[0] == 1], legal)
                searches += 1
                choices.append(pairs)
            next_dp = {}
            for used, (chosen, assignment) in dp.items():
                bits = all_bits ^ used
                while True:
                    state = used | bits
                    extra = choices[bits]
                    if state not in next_dp or len(chosen)+len(extra) > len(next_dp[state][0]):
                        next_dp[state] = (chosen+extra,
                                          assignment | {g: v for g, bit in free.items() if bit & bits})
                    if not bits:
                        break
                    bits = (bits-1) & ~used
            dp = next_dp
        extra, assignment = dp[all_bits]
        pairs = tuple(forced)+extra
        if best is not None and len(values)-len(pairs) >= len(best):
            continue
        actual = fixed | {a: (known | assignment)[g] for a, g in groups.items()}
        actions = []
        for a, b in pairs:
            if a in pos:
                when = 2*pos[a]
            elif b in pos:
                when = 2*pos[b]
            else:
                when = 2*pos[0, interior[b]]+1
            atom = (put(a[1], actual[b], actual[a]) if a[1] == b[1]
                    else move(a[1], b[1], actual[a]))
            actions.append((when, atom))
        used = {e for pair in pairs for e in pair}
        for a in sorted(values.keys()-used):
            when = 2*pos[a] if a in pos else (-1 if not a[0] else 2*len(blocks))
            atom = (put(a[1], actual[a], Guard.ABSENT) if a[0]
                    else delete(a[1], actual[a]))
            actions.append((when, atom))
        best = tuple(atom for _, atom in sorted(actions, key=lambda row: row[0]))
        if compile_edits(best) != plan:
            raise AssertionError("non-equivalent candidate")
    if best is None:
        raise ValueError("inconsistent plan")
    return Minimum(best, len(values), orders, searches)
