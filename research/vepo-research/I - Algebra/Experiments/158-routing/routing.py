"""Shortest guarded symbolic relocations with few roots. Python 3.13."""
from dataclasses import dataclass

from events import _blocks
from guards import Guard, Leaf, Original, compile_edits, delete, move, prefixes, put
from realize import _parking, possible


@dataclass(frozen=True)
class Route:
    atoms: tuple
    orders: int
    searches: int


def _path(blocks, gaps, own, source, target, roots, park):
    # Nodes are root leaves, private children and two endpoint markers.
    old, new = object(), object()
    start = source if source in roots else old
    goal = target if target in roots else new
    names = {old: source, new: target}
    origin, dest = (next((p for p in prefixes(q) if p in roots), None)
                    for q in (source, target))
    spaces = []
    for free in gaps:
        slots = [park[r] for r in free]
        if origin in free:
            slots.append(old)
        if dest in free:
            slots.append(new)
        spaces.append(slots)
    dp = {start: ()}
    for i, available in enumerate(spaces):
        def advance(action, at):
            result = {}
            for x, trace in dp.items():
                for y in action(x):
                    if y != x:
                        p, q = names.get(x, x), names.get(y, y)
                        if p == q:
                            continue
                        path = trace + ((at, move(p, q)),)
                    else:
                        path = trace
                    if y not in result or len(path) < len(result[y]):
                        result[y] = path
            return result

        # Never leave a selected root occupation in an open gap.
        def inside(x):
            if x in roots or x == new:
                return [x]
            return [x] + [y for y in available if y != old]

        dp = advance(inside, 2*i)
        if i == len(blocks) or not dp:
            break
        block = blocks[i]
        used = [e for e in block if e in own]
        if used and len(used) != len(block):
            return None
        from_root = next((p for d, p in used if not d), None)
        to_root = next((p for d, p in used if d), None)
        if from_root and from_root == to_root:
            return None

        def cross(x):
            if not used:
                return [x] if x in roots or x in spaces[i+1] else []
            if from_root:
                if x != from_root:
                    return []
            elif x in roots or x == new:
                return []
            return [to_root] if to_root else [y for y in spaces[i+1] if y != old]

        dp = advance(cross, 2*i+1)
    return dp.get(goal)


def _orders(plan, temp):
    roots = plan.roots
    initial = set(roots).intersection(dict(plan.inputs))
    final = set(roots).intersection(dict(plan.outputs))
    events = {(0, p) for p in initial | temp} | {(1, p) for p in final | temp}
    for blocks in _blocks(events):
        held = initial.copy()
        gaps = [tuple(p for p in roots if p not in held)]
        for block in blocks:
            if len(block) == 2 and block[0][1] == block[1][1]:
                break
            if any((p in held) == bool(side) for side, p in block):
                break
            held.symmetric_difference_update(p for _, p in block)
            gaps.append(tuple(p for p in roots if p not in held))
        else:
            yield blocks, gaps


def _extend(dp, choices, full):
    next_dp = {}
    for used, trace in dp.items():
        mask = full ^ used
        while True:
            path = choices.get(mask)
            if path is not None:
                key = used | mask
                if key not in next_dp or len(trace)+len(path) < len(next_dp[key]):
                    next_dp[key] = trace + path
            if not mask:
                break
            mask = (mask-1) & ~used
    return next_dp


def minimum(plan, scratch=Leaf(0o100644, b'temporary')):
    """Every input a required unknown, every source survives exactly once."""
    feasible = possible(plan)
    transfers = {v.path: q for q, v in plan.outputs if isinstance(v, Original)}
    if len(transfers) != len(plan.outputs) or len(transfers) != len(plan.inputs):
        raise ValueError("requires a bijection of unknown leaves")
    if not feasible:
        return None
    roots = set(plan.roots)
    temp = roots - dict(plan.inputs).keys() - dict(plan.outputs).keys()
    bits = {r: 1 << i for i, r in enumerate(sorted(temp))}
    full = (1 << len(bits))-1
    pools = {r: _parking(plan, r) for r in roots}
    park = {s: {r: next(g) for r, g in pools.items()} for s in transfers}
    orders = searches = 0
    best = None
    for blocks, gaps in _orders(plan, temp):
        orders += 1
        owners = [{(d, p) for p, bit in bits.items() if mask & bit for d in (0, 1)}
                  for mask in range(full+1)]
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
            actions = list(trace)
            extra = owners[full ^ used]
            for i, block in enumerate(blocks):
                if block[0] not in extra:
                    continue
                d, p = block[0]
                if len(block) == 2:
                    atom = move(p, block[1][1], scratch)
                else:
                    atom = put(p, scratch, Guard.ABSENT) if d else delete(p, scratch)
                actions.append((2*i+1, atom))
            if best is None or len(actions) < len(best):
                best = tuple(a for _, a in sorted(actions, key=lambda row: row[0]))
                if compile_edits(best) != plan:
                    raise AssertionError("non-equivalent candidate")
    if best is None:
        raise AssertionError("missing schedule")
    return Route(best, orders, searches)
