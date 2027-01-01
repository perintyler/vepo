"""Compile shortest, peak-optimal routes to a CNF on intermediate states."""

from collections import Counter, defaultdict
from graphlib import TopologicalSorter

from image_front import signed
from migration_check import require
from nearest_reduce import reduce_formula, representatives
from repair_rules import labels, toggle, toggled, valid


def closure(rows, variables, work):
    """Compose signed substitutions back to original coordinates."""
    mapping = {i: i for i in variables}
    fixed = set()
    for _ in range(40):
        work.charge("passes", 1)
        reduced, remaining, units, rep = reduce_formula(rows, variables, work)
        updated = {}
        for i, t in mapping.items():
            if abs(t) in rep:
                updated[i] = rep[abs(t)] * (1 if t > 0 else -1)
            else:
                require(t in units or -t in units)
                fixed.add(i if t in units else -i)
        if remaining == variables and reduced == rows:
            return reduced, remaining, fixed, updated
        mapping = updated
        variables, rows = remaining, reduced
    raise OverflowError("closure passes")


def endpoints(variables, hard, observations, left, right, work):
    """Certify unique closest lifts and an unconditional peak lower bound."""
    if len(variables) > 8192:
        raise OverflowError("route variables")
    a, b = [set(hard) | signed(observations, side) for side in (left, right)]
    x, y = [closure(rows, variables, work)[2] for rows in (a, b)]
    opposed = set(map(abs, x & {-t for t in y}))
    # At the lower bound no other coordinate may move.
    joint = a | {toggled(c, opposed) for c in b}
    _, free, fixed, _ = closure(joint, variables, work)
    if free:
        raise OverflowError("endpoint uniqueness uncertified")
    require(set(map(abs, fixed)) == variables)
    start = {i: i in fixed for i in variables}
    end = toggle(start, opposed)
    require(valid(start, a) and valid(end, b))
    require(labels(start, observations) == left and labels(end, observations) == right)
    rep = closure(set(hard), variables, work)[3]
    sizes = Counter(map(abs, rep.values()))
    peak = max((sizes[abs(rep[i])] for i in opposed), default=0)
    return start, end, peak


def lifetime(start, end, hard, work):
    """A clause fails iff all retiring bits moved before any arriving bit."""
    pins = {(i if v else -i,) for i, v in start.items() if end[i] == v}
    rows, variables, _, rep = closure(set(hard) | pins, set(start), work)
    require(set(rep) == {i for i in start if start[i] != end[i]})
    groups = defaultdict(list)
    initial = {}
    for i, t in rep.items():
        groups[abs(t)].append(i)
        value = start[i] == (t > 0)
        require(initial.setdefault(abs(t), value) == value)
    require(variables == groups.keys())
    rules = []
    for clause in rows:
        work.charge("rules", len(clause), 2000000)
        retiring = {abs(t) for t in clause if initial[abs(t)] == (t > 0)}
        arriving = {abs(t) for t in clause} - retiring
        require(retiring and arriving and len(retiring | arriving) == len(clause))
        rules.append((retiring, arriving))
    return dict(groups), rules, pins


def components(weights, rules, work):
    """Union every possible witness arc, including mutually exclusive ones."""
    arcs = set()
    for retiring, arriving in rules:
        work.charge("arcs", len(retiring)*len(arriving), 2000000)
        arcs.update((a, r) for a in arriving for r in retiring)
    rep = representatives(set(weights), [(-a, r) for a, r in arcs], work)
    groups = defaultdict(set)
    graph = TopologicalSorter()
    for i in sorted(weights):
        groups[rep[i]].add(i)
        graph.add(rep[i])
    for a, r in sorted(arcs):
        if rep[a] != rep[r]:
            graph.add(rep[r], rep[a])
    return [groups[i] for i in graph.static_order()]


def contexts(block, rules, work):
    """Before the cut use earlier arrivals. Reverse and complement for the other leg."""
    left, right = [], []
    for r, a in rules:
        work.charge("incidence", len(r)+len(a))
        if r & block and a & block:
            if r <= block:
                left.append((r, a & block, a-block))
            if a <= block:
                right.append((a, r & block, r-block))
    return left, right


def reachable(bits, local, outside, weights, cap, work):
    """Subset DP with a predecessor for each reachable mask. Index zero is empty."""
    size = 1 << len(bits)
    index = {i: 1 << j for j, i in enumerate(bits)}
    active = [(sum(index[i] for i in r), sum(index[i] for i in a))
              for r, a, ext in local if not outside & ext]
    cost = [0]
    for i in bits:
        cost.extend([d+weights[i] for d in cost])
    previous = {0: None}
    good, bad = 1, 0
    for mask in range(1, size):
        work.charge("tested", len(active))
        if any(mask & r == r and not mask & a for r, a in active):
            continue
        step = mask
        while step:
            work.charge("moves", 1)
            if cost[step] <= cap and mask ^ step in previous:
                previous[mask] = mask ^ step
                good |= 1 << mask
                break
            step = (step-1) & mask
        else:
            bad |= 1 << mask
    return previous, good, bad


def exclusions(bits, local, weights, cap, work):
    """Merge unreachable assignments only while disjoint from every reachable mask."""
    ext = sorted(set().union(*(t for _, _, t in local)))
    if len(bits) > 12 or len(bits)+len(ext) > 16:
        raise OverflowError("component scope")
    size = 1 << len(bits)
    work.charge("subsets", size << len(ext), 2000000)
    for env in range(1 << len(ext)):
        outside = {i for j, i in enumerate(ext) if env >> j & 1}
        _, good, bad = reachable(bits, local, outside, weights, cap, work)
        guard = tuple(-i if i in outside else i for i in ext)
        while bad:
            mask = (bad & -bad).bit_length()-1
            cube = 1 << mask
            clause = []
            for j, i in enumerate(bits):
                work.charge("cube_words", (size+63)//64)
                delta = 1 << j
                wider = cube | (cube >> delta if mask & delta else cube << delta)
                if wider & good:
                    clause.append(-i if mask & delta else i)
                else:
                    cube = wider
            require(cube.bit_length() <= size and not cube & good)
            bad &= ~cube
            work.charge("nogood", len(guard)+len(clause), 2000000)
            yield guard + tuple(clause)


class Route:
    """Static validation plus both reachability tests on every heavy component."""

    exclusions = staticmethod(exclusions)

    def __init__(self, start, end, hard, cap, work):
        require(start.keys() == end.keys() and valid(start, hard) and valid(end, hard))
        self.start, self.end, self.cap = start, end, cap
        self.hard = set(hard)
        groups, rules, pins = lifetime(start, end, hard, work)
        self.groups = groups
        self.weights = {i: len(g) for i, g in groups.items()}
        self.blocks = []
        self.cuts = set()

        def literal(t):
            i = groups[abs(t)][0]
            return i if (t > 0) == end[i] else -i

        for block in components(self.weights, rules, work):
            parts = None
            if sum(self.weights[i] for i in block) > cap:
                parts = contexts(block, rules, work)
                for sign, local in zip((1, -1), parts):
                    for clause in self.exclusions(sorted(block), local, self.weights, cap, work):
                        self.cuts.add(tuple(literal(sign*t) for t in clause))
            self.blocks.append((block, parts))
        self.rows = self.hard | pins | self.cuts
        if not valid(start, self.rows) or not valid(end, self.rows):
            raise OverflowError("peak lower bound unattained")

    def leg(self, block, local, target, work):
        chosen = block & target
        if not chosen:
            return []
        if local is None:
            return [chosen]
        bits = sorted(block)
        work.charge("subsets", 1 << len(bits), 2000000)
        previous, _, _ = reachable(bits, local, target-block, self.weights, self.cap, work)
        mask = sum(1 << j for j, i in enumerate(bits) if i in chosen)
        require(mask in previous)
        result = []
        while mask:
            step = mask ^ previous[mask]
            result.append({i for j, i in enumerate(bits) if step >> j & 1})
            mask = previous[mask]
        return result[::-1]

    def expand(self, middle, work):
        require(valid(middle, self.rows))
        selected = {i for i, g in self.groups.items() if self.start[g[0]] != middle[g[0]]}
        left, right = [], []
        for block, parts in self.blocks:
            first, last = parts or (None, None)
            left.extend(self.leg(block, first, selected, work))
            right.extend(self.leg(block, last, self.groups.keys()-selected, work)[::-1])
        steps = [sorted(i for j in row for i in self.groups[j]) for row in left+right]
        require(max(map(len, steps), default=0) <= self.cap)
        require(sum(map(len, steps)) == sum(self.start[i] != self.end[i] for i in self.start))
        cur = self.start
        for j in range(len(steps)+1):
            work.charge("verify", len(cur)+sum(1+len(c) for c in self.hard))
            require(valid(cur, self.hard))
            if j == len(left):
                require(cur == middle)
            if j < len(steps):
                cur = toggle(cur, steps[j])
        require(cur == self.end)
        return steps, len(left)
