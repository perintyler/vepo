"""Shortest words for the full nonzero language of guards.py (Python 3.13)."""
from events import _blocks, _match
from guards import Guard, Leaf, Original, compile_edits, delete, move, prefixes, put
from realize import _parking, possible
from routing import Route, _extend, _path


def _schedules(roots, initial, final, temp):
    events = {(0, p) for p in initial | temp} | {(1, p) for p in final | temp}
    for blocks in _blocks(events):
        held = initial.copy()
        gaps = [tuple(p for p in roots if p not in held)]
        for block in blocks:
            for side, p in block:
                if side == (p in held):
                    break
                held.symmetric_difference_update((p,))
            else:
                gaps.append(tuple(p for p in roots if p not in held))
                continue
            break
        else:
            yield blocks, gaps


def _match_groups(fixed, single, groups, free, labels, pos, owner):
    """Allocate free components and save an optimal completion per profile."""
    def time(e):
        side, _ = e
        if e in pos:
            return 2*pos[e]+1-side
        return 2*pos[1-side, owner[e]]+side

    def legal(b, a):
        return not (a in pos and b in pos) and time(b) <= time(a)

    full = (1 << len(set(free.values())))-1
    wild = [a for a in owner if fixed[a] is Guard.ANY]
    width = 2*len(set(pos.values()))
    empty = (0,)*width
    dp = {(0, empty): ((), (), {})}
    for v in labels:
        options = []
        for mask in range(full+1):
            nodes = [a for a in owner if fixed[a] == v]
            nodes += [a for a in single if groups[a] == v or
                      (a in free and mask & free[a])]
            supply = [a for a in nodes if not a[0]]
            demand = sorted((b for b in nodes if b[0]), key=time, reverse=True)
            pairs = _match(demand, supply, legal)
            taken = {b for b, a in pairs}
            rest = tuple(b for b in demand if b not in taken)
            counts = [0]*width
            if wild:
                for b in rest:
                    counts[time(b)] += 1
            options.append((tuple((a, b) for b, a in pairs), rest, tuple(counts)))
        next_dp = {}
        for (used, profile), (trace, left, assignment) in dp.items():
            mask = full ^ used
            while True:
                pairs, rest, counts = options[mask]
                key = (used | mask, tuple(x+y for x, y in zip(profile, counts)))
                if key not in next_dp or len(trace)+len(pairs) > len(next_dp[key][0]):
                    next_dp[key] = (trace+pairs, left+rest,
                                    assignment | {a: v for a in free if free[a] & mask})
                if not mask:
                    break
                mask = (mask-1) & ~used
        dp = next_dp
    best = None
    for (mask, _), (pairs, rest, assignment) in dp.items():
        if mask == full:
            extra = _match(wild, rest, lambda a, b: legal(b, a))
            if best is None or len(pairs)+len(extra) > len(best[0]):
                best = pairs+extra, assignment
    return best


def _residual(blocks, roots, fixed, leftover, scratch):
    pos = {e: i for i, block in enumerate(blocks) for e in block}
    boundary = {a for a in fixed if a in pos} | leftover
    owner = {a: next(r for r in prefixes(a[1]) if r in roots) for a in fixed if a not in pos}
    forced = [block for block in blocks if len(block) == 2 and block[0] in boundary]
    single = [b[0] for b in blocks if len(b) == 1 and b[0] in boundary]
    group = {a: a for a in boundary}
    links = [((0, p), (1, p)) for d, p in leftover if not d]
    links += [(a, b) for a, b in forced if a[1] != b[1]]
    for a, b in links:
        x, y = group[a], group[b]
        group = {e: (x if g == y else g) for e, g in group.items()}
    pinned = {a: fixed[a] for a in boundary if a in fixed and fixed[a] is not Guard.ANY}
    known = {group[a]: v for a, v in pinned.items()}
    if any(known[group[a]] != v for a, v in pinned.items()):
        return None
    bits = {g: 1 << i for i, g in enumerate(sorted(set(group.values())-known.keys()))}
    groups = {a: known.get(g) for a, g in group.items()}
    free = {a: bits[g] for a, g in group.items() if g in bits}
    labels = list(dict.fromkeys([scratch, Guard.PRESENT] +
                                [v for v in fixed.values() if isinstance(v, Leaf)]))
    pairs, assignment = _match_groups(fixed, single, groups, free, labels, pos, owner)
    pairs = tuple(forced) + pairs
    values = fixed | groups | assignment
    for a in owner:
        if fixed[a] is Guard.ANY:
            values[a] = scratch
    for a, b in pairs:
        if a in owner and fixed[a] is Guard.ANY:
            values[a] = values[b]

    def constant(e):
        return scratch if values[e] is Guard.PRESENT else values[e]

    direct = {a for a, b in forced if a[1] == b[1] and fixed[a] is Guard.ANY}
    actions = [(-1, put(a[1], constant(a))) for a, v in fixed.items()
               if v is Guard.ANY and a not in direct]
    for a, b in pairs:
        if a in pos:
            at = 2*pos[a]+1
        elif b in pos:
            at = 2*pos[b]+1
        else:
            at = 2*pos[0, owner[b]]+2
        atom = (put(a[1], constant(b), fixed[a]) if a[1] == b[1]
                else move(a[1], b[1], values[a]))
        actions.append((at, atom))
    taken = {e for pair in pairs for e in pair}
    for a in sorted(values.keys()-taken):
        at = 2*pos[a]+1 if a in pos else (2*len(blocks) if a[0] else 0)
        atom = put(a[1], constant(a), Guard.ABSENT) if a[0] else delete(a[1], values[a])
        actions.append((at, atom))
    return tuple(actions)


def minimum(plan, scratch=Leaf(0o100644, b'temporary')):
    """Return an optimal Route, or None for a nonzero plan outside the image."""
    if not possible(plan):
        return None
    transfers = {v.path: q for q, v in plan.outputs if isinstance(v, Original)}
    fixed = {(0, p): v for p, v in plan.inputs if p not in transfers}
    fixed.update({(1, p): v for p, v in plan.outputs if isinstance(v, Leaf)})
    roots = set(plan.roots)
    initial = roots.intersection(dict(plan.inputs))
    final = roots.intersection(dict(plan.outputs))
    temp = roots-initial-final
    bits = {r: 1 << i for i, r in enumerate(sorted(temp))}
    full = (1 << len(bits))-1
    pools = {r: _parking(plan, r) for r in roots}
    park = {s: {r: next(g) for r, g in pools.items()} for s in transfers}
    orders = searches = 0
    best = None
    owners = [{(d, p) for p, bit in bits.items() if mask & bit for d in (0, 1)}
              for mask in range(full+1)]
    for blocks, gaps in _schedules(plan.roots, initial, final, temp):
        orders += 1
        dp = {0: ()}
        for s, t in transfers.items():
            choices = {}
            for mask, assigned in enumerate(owners):
                searches += 1
                path = _path(blocks, gaps, assigned | {(0, s), (1, t)}, s, t, roots, park[s])
                if path is not None:
                    choices[mask] = path
            dp = _extend(dp, choices, full)
            if not dp:
                break
        for used, trace in dp.items():
            extra = _residual(blocks, roots, fixed, owners[full ^ used], scratch)
            if extra is None:
                continue
            actions = trace + extra
            if best is None or len(actions) < len(best):
                best = tuple(a for _, a in sorted(actions, key=lambda row: row[0]))
                if compile_edits(best) != plan:
                    raise AssertionError("non-equivalent candidate")
    if best is None:
        raise AssertionError("missing schedule")
    return Route(best, orders, searches)
