"""A common reduced-cost certificate for hard budgets across one donor jump."""

from collections import defaultdict
from itertools import product

from attached_inverse import invert, observe, satisfies
from attached_rules import TRUE
from donor_response import labels
from migration_check import require
from order_blocks import Work
from overlap_cover import refine
from preference_cores import simplify_units, soft


def donor_span(response, work):
    """Prove the sum of donor distances is constant even before screening."""
    p = response.problem
    a = p.a
    image = observe(a.atlas.paths, p.old, work)
    old, _ = invert(a.atlas, image, a.source, a.rules, a.archive, work)
    for i, args in a.gates.items():
        old[i] = satisfies(args, old)
    pins, _ = simplify_units(a.clauses, work)
    pins.add(TRUE)
    missing = set()
    distance = 0
    for j, present in enumerate(labels(p.chunks, old)):
        _, _, r, g, length, _ = p.chunks[j]
        if present != response.target[j]:
            distance += length
        else:
            require(present)
            missing.update({r, g} - pins)
    for lit in sorted(missing):
        require(simplify_units(a.clauses + [(-lit,)], work) is None)
    return distance


def upper_bounds(response, work):
    """Accumulate best known total losses under each cap using legal bit flips."""
    p = response.problem
    pins, rows = simplify_units(p.clauses, work)
    require(886 not in set(map(abs, pins)))
    require([c for c in rows if 886 in map(abs, c)] == [(-886, 2109)])
    affected = [j for j, (_, _, r, g, _, _) in enumerate(p.chunks)
                if 886 in (abs(r), abs(g))]
    require(affected == [484, 485])
    require(all(p.chunks[j][2] == TRUE for j in affected))
    # An active occurrence with guard 2109 discharges the sole implication.
    require(p.chunks[1842][3] == 2109 and response.target[1842])
    mask = sum(1 << j for j in affected)
    _, left, high, x = response.lines[80]
    _, right, low, y = response.lines[81]
    require(x ^ y == mask and not y & mask)
    require(high - low == sum(p.chunks[j][4] for j in affected))
    work.charge("bounds", high-low+1, 400000)
    bounds = [None] * (high-low+1)

    def record(d, value):
        if d <= high:
            k = max(0, d-low)
            if bounds[k] is None or value < bounds[k]:
                bounds[k] = value

    for _, loss, d, z in response.lines:
        require(not (z >> 1842 & 1) and (z & mask) in (0, mask))
        record(d, loss)
        sign = -1 if z & mask else 1
        record(d + sign*(high-low), loss + sign*(left-right))
    require(bounds[0] is not None)
    for j in range(1, len(bounds)):
        if bounds[j] is None or bounds[j] > bounds[j-1]:
            bounds[j] = bounds[j-1]
    return bounds


def interactions(groups):
    """Connected components of the preference conflict hypergraph."""
    incident = defaultdict(set)
    for j, group in enumerate(groups):
        for i in group:
            incident[i].add(j)
    unseen = set(incident)
    while unseen:
        todo = [min(unseen)]
        unseen.remove(todo[0])
        touched = set()
        for i in todo:
            for j in incident[i] - touched:
                touched.add(j)
                for other in groups[j]:
                    if other in unseen:
                        unseen.remove(other)
                        todo.append(other)
        yield sorted(todo), [groups[j] for j in sorted(touched)]


def flexible(groups, change, bound, work):
    """Find every label that can change in the conflict relaxation within bound."""
    covered = set()
    free = set()
    for ids, rows in interactions(groups):
        covered.update(ids)
        require(len(ids) < 18)
        work.charge("cover_patterns", 1 << len(ids), 400000)
        for values in product((False, True), repeat=len(ids)):
            flips = {i for i, v in zip(ids, values) if v}
            if not all(any((change[i] < 0) ^ (i in flips) for i in row) for row in rows):
                continue
            excess = sum(change[i] for i in flips)
            require(excess >= 0)
            if excess <= bound:
                free.update(flips)
    for i, value in enumerate(change):
        if i not in covered:
            require(value >= 0)
            if value <= bound:
                free.add(i)
    return free


class Window:
    """Reference the nearer endpoint of the jump. Keep integer scaling throughout."""

    def __init__(self, response):
        require(response.side == "new")
        p = response.problem
        self.response = response
        self.work = Work()
        self.span = donor_span(response, self.work)
        self.t, self.loss, self.low, self.mask = response.lines[81]
        self.high = response.lines[80][2]
        self.price = p.a.total * self.t.numerator
        self.scale = self.t.denominator
        bounds = upper_bounds(response, self.work)
        self.cap = max((v-self.loss)*self.scale + self.price*j for j, v in enumerate(bounds))
        self.x = response.model(self.mask, self.work)
        require(isinstance(self.x, dict))
        self.present = labels(p.chunks, self.x)
        self.distance = []
        self.change = []
        prefs, weights, ids = [], [], []
        for j, (_, _, r, g, b, v) in enumerate(p.chunks):
            step = -b if self.mask >> j & 1 else b
            delta = b * (p.a.total-2*v) * (-1 if self.present[j] else 1)
            cost = self.scale*delta + self.price*step
            self.distance.append(step)
            self.change.append(cost)
            if cost:
                ids.append(j)
                weights.append(abs(cost))
                prefs.append(soft(r, g, self.present[j] ^ (cost < 0)))
        groups, penalty, _, _ = refine(p.clauses, prefs, weights, self.work)
        require(penalty == sum(-v for v in self.change if v < 0))
        self.groups = [[ids[i] for i in group] for group in groups]
        self.free = flexible(self.groups, self.change, self.cap, self.work)
        forced = p.clauses.copy()
        for j, (_, _, r, g, _, _) in enumerate(p.chunks):
            if j not in self.free:
                forced.extend(soft(r, g, self.present[j]))
        pins, self.rows = simplify_units(forced, self.work)
        self.fixed = {abs(i): i > 0 for i in pins}
        require(all(self.x[i] == v for i, v in self.fixed.items()))
        self.variables = (p.a.source | p.a.gates.keys()) - self.fixed.keys()
