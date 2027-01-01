"""Pack a known feasible monotone route without changing a specified boundary."""

from collections import defaultdict

from migration_check import require
from nearest_reduce import representatives
from repair_rules import holds, toggle, valid


def jobs(start, hard, steps, work):
    """Retain one arrival no later than the last retirement in each changing clause."""
    when = {i: j for j, group in enumerate(steps) for i in group}
    require(len(when) == sum(map(len, steps)))
    edges = set()
    for clause in hard:
        work.charge("clause", len(clause))
        if any(abs(t) not in when and holds(start, t) for t in clause):
            continue
        a, i = min((when[abs(t)], abs(t)) for t in clause if abs(t) in when and not holds(start, t))
        b, j = max((when[abs(t)], abs(t)) for t in clause if abs(t) in when and holds(start, t))
        require(a <= b)
        if i != j:
            edges.add((i, j))
    work.charge("packet_edges", len(edges), 2000000)
    rep = representatives(set(when), [(-i, j) for i, j in edges], work)
    groups = defaultdict(list)
    for i in when:
        groups[rep[i]].append(i)
    deps = {i: set() for i in groups}
    for i, j in edges:
        if rep[i] != rep[j]:
            deps[rep[j]].add(rep[i])
    return groups, deps


def schedule(groups, deps, cap, work):
    """Largest fitting available job first. Newly enabled jobs may join the batch."""
    steps = []
    left = set(groups)
    while left:
        batch = []
        while len(batch) < cap:
            work.charge("packet_scan", sum(len(deps[i])+1 for i in left))
            available = [i for i in left if len(batch)+len(groups[i]) <= cap and not left & deps[i]]
            if not available:
                break
            i = max(available, key=lambda i: (len(groups[i]), -i))
            left.remove(i)
            batch.extend(groups[i])
        require(batch)
        steps.append(sorted(batch))
    return steps


def leg(start, end, hard, cap, steps, work):
    groups, deps = jobs(start, hard, steps, work)
    adjacent = []
    for batch in steps:
        if not adjacent or len(adjacent[-1])+len(batch) > cap:
            adjacent.append([])
        adjacent[-1].extend(batch)
    ordered = schedule(groups, deps, cap, work)
    best = min((steps, adjacent, ordered), key=len)
    distance = sum(start[i] != end[i] for i in start)
    require(sum(map(len, best)) == distance)
    lower = (distance+cap-1)//cap if cap else 0
    require(len(best) >= lower)
    current = start
    cost = len(start)+sum(len(c)+1 for c in hard)
    for batch in best:
        work.charge("packet_verify", cost)
        require(0 < len(batch) <= cap)
        current = toggle(current, batch)
        require(valid(current, hard))
    require(current == end)
    return best, dict(lower=lower, original=len(steps), adjacent=len(adjacent), ordered=len(ordered))


def compact(route, middle, steps, split, work):
    left, a = leg(route.start, middle, route.hard, route.cap, steps[:split], work)
    right, b = leg(middle, route.end, route.hard, route.cap, steps[split:], work)
    lower = a["lower"]+b["lower"]
    report = dict(before=a, after=b, lower=lower, attained=len(left)+len(right) == lower)
    return left+right, len(left), report
