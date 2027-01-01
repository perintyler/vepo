"""Two-file routes through an extended family of lexical source projections."""

import argparse
from collections import Counter, defaultdict
from hashlib import sha256
import json

from direct_route import library, mask_table, project, splice
from item_family import relation
from line_edits import _lines, read_snapshot
from migration_check import require
from order_blocks import Work
from source_ordinal import Atlas, injective, quotient
from splice_proof import discover, files
from visit_route import MODULE, REFS


EARLY, LATE = 1399, 2183
PLAN = ((-1247,), (-211,), (-125,), (122,), (205,), (1240,), (1427,),
        (1599,), (-1426,), (-213,), (204, 206, 217, 220))
HINTS = ((400, 412, 415, 419, 421),
         (1082, 1091, 1092, 1093, 1103, 1117, 1118, 1119, 1120, 1121, 1123, 1124, 1125))
FIRST = {343, 735, 837, 863, 891, 913, 932, 933, 961, 1038, 1387, 1388, 1389, 1390,
         1392, 1394, 1395, 1399, 1400, 1402, 1403, 1404, 1468, 1475, 1476, 1478,
         1618, 1621, 1624, 1763, 1775, 1835, 2020, 2069, 2134, 2135, 2142, 2170, 2183}
SECOND = FIRST | {1426, 1550, 1616, 1617, 1622, 1623, 1649, 1774, 1778, 2127, 2132}


def staged(atlas, old, new, work):
    """Check inclusion on the diagonal and injectivity on a larger family."""
    require(atlas.ids == set(range(1, LATE)))
    streams = [list(row) for row in atlas.streams]
    (i, j, buf), = [(i, j, b) for i, row in enumerate(streams)
                    for j, (g, b) in enumerate(row) if g == EARLY]
    lines = _lines(buf)
    require(lines[1] == b"impl BaseMerkleCache {\n" and lines[-1] == b"}\n")
    require(lines[12].strip() == b"}" and not MODULE.search(buf))
    parts = [(EARLY, b"".join(lines[:13])), (LATE, b"".join(lines[13:-1])),
             (EARLY, lines[-1])]
    require(all(b.endswith(b"\n") for _, b in parts) and b"".join(b for _, b in parts) == buf)
    streams[i][j:j+1] = parts
    independent = list(streams)
    independent[i] = list(streams[i])
    independent[i][j+2] = (LATE+1, lines[-1])
    injective(independent, LATE+1, work)
    clauses = set(relation(old, new, atlas.paths, streams, work)) | {(-LATE, EARLY)}
    tied = set()
    for c in clauses:
        row = {EARLY if x == LATE else -EARLY if x == -LATE else x for x in c}
        if not any(-x in row for x in row):
            tied.add(tuple(sorted(row)))
    require(tied == set(atlas.clauses))
    return streams, sorted(clauses)


def reduce_plan(labels, clauses, plan):
    """Validate using the earliest group touching each clause."""
    owners = {}
    for j, row in enumerate(plan):
        require(row and files(set(map(abs, row)), labels) <= 2)
        for x in row:
            require(abs(x) in labels and abs(x) not in owners)
            owners[abs(x)] = j
    remaining = []
    for row in clauses:
        hits = [owners[abs(x)] for x in row if abs(x) in owners]
        if hits:
            require(set(plan[min(hits)]).intersection(row))
        else:
            remaining.append(row)
    return {v: s for v, s in labels.items() if v not in owners}, remaining


def valid(state, clauses):
    return all(any((abs(x) in state) == (x > 0) for x in row) for row in clauses)


def normalize(state, plan):
    current = set(state)
    steps = []
    for row in plan:
        step = {abs(x) for x in row if (abs(x) in current) != (x > 0)}
        if step:
            current ^= step
            steps.append(step)
    return current, steps


def pack_pair(start, end, labels, clauses):
    """Try one witness per projected clause. Refusal leaves the proof route available."""
    from splice_pack import pack, partial, tie

    changed, rows = project(start, end, clauses)
    local = {v: labels[v] for v in changed}
    graph = {v: set() for v in changed}
    up = {i: {i} for i in changed}
    down = {i: {i} for i in changed}
    work = Work()

    def score(a, b):
        work.charge("offers", 1)
        if b in down[a]:
            return 0
        if a not in down[b]:
            return 1
        return 1 + files(down[b] & up[a], local)

    for left, right in sorted(rows, key=lambda row: len(row[0])*len(row[1])):
        size, a, b = min((score(a, b), a, b) for a in left for b in right)
        if size > 3:
            return None
        graph[a].add(b)
        if size:
            before, after = list(up[a]), list(down[b])
            work.charge("reach", len(before)*len(after))
            for i in before:
                down[i].update(after)
            for i in after:
                up[i].update(before)
    dag, blocks, rejected = tie(graph, local, work, width=2)
    dag, blocks = partial(dag, blocks, local, rejected, work, width=2)
    return pack(dag, blocks, local, work, width=2)


def shorten(start, end, steps, clauses, labels):
    """Try omitting temporary toggles and combining adjacent steps."""
    work = Work()
    delta = start ^ end
    for v in sorted(set().union(*steps) - delta):
        if len(steps)*len(clauses) + work["test"] > 40_000_000:
            break
        state = set(start)
        for step in steps:
            state ^= step - {v}
            work.charge("test", len(clauses))
            if not valid(state, clauses):
                break
        else:
            steps = [s - {v} for s in steps if s - {v}]
    merged = []
    for step in steps:
        if merged and files(merged[-1] | step, labels) <= 2:
            step = merged.pop() ^ step
        if step:
            merged.append(step)
    return merged



def route(start, end, labels, clauses, plan, hints, work):
    """Return a verified universal menu and a route for the specified pair."""
    require(start | end <= labels.keys() and valid(start, clauses) and valid(end, clauses))
    free, residual = reduce_plan(labels, clauses, plan)
    tests = discover(free, residual, work, width=2, hints=hints)
    if files(start ^ end, labels) <= 2:
        return ([start ^ end] if start != end else []), len(tests)
    try:
        direct = pack_pair(start, end, labels, clauses)
    except OverflowError:
        direct = None
    if direct is not None:
        return direct, len(tests)
    a, left = normalize(start, plan)
    b, right = normalize(end, plan)
    changed, active = project(a, b, residual)
    require(changed <= free.keys())
    menu = [g for g in library(free, free, tests) if files(g, free) <= 2]
    middle = splice(changed, active, free, menu, mask_table(free, menu), work, width=2)
    steps = shorten(start, end, left + middle + right[::-1], clauses, labels)
    return steps, len(tests)


def seven(clauses, locations):
    """A seven-file face admitting only the two specified endpoints."""
    require(valid(FIRST, clauses) and valid(SECOND, clauses))
    delta = sorted(FIRST ^ SECOND)
    require(len(delta) == 11 and len({locations[i] for i in delta}) == 7)
    incident = [c for c in clauses if any(abs(x) in delta for x in c)]
    for mask in range(1, (1 << len(delta))-1):
        splice_state = FIRST ^ {x for j, x in enumerate(delta) if mask >> j & 1}
        require(not valid(splice_state, incident))


class Detour:
    def __init__(self, old, new):
        self.atlas = Atlas(old, new)
        self.streams, self.clauses = staged(self.atlas, old, new, Work())
        self.rep, self.rules = quotient(set(range(1, LATE+1)), self.clauses, Work())
        self.labels = defaultdict(set)
        self.locations = {}
        self.groups = defaultdict(set)
        for i, stream in enumerate(self.streams):
            for g, _ in stream:
                if g:
                    v = abs(g)
                    require(self.locations.setdefault(v, i) == i)
                    self.labels[self.rep[v]].add(i)
                    self.groups[self.rep[v]].add(v)
        require(self.locations.keys() == self.rep.keys())
        self.helpers = {i for row in PLAN for x in row for i in self.groups[abs(x)]}
        require(len(self.helpers) == 14)
        require(max(map(len, self.labels.values())) == 2)
        seven(self.clauses, self.locations)

    def indexed(self, rank):
        state = {i for i, b in self.atlas.select(rank).items() if b}
        if EARLY in state:
            state.add(LATE)
        return state

    def expand(self, selection):
        return set().union(*(self.groups[v] for v in selection))

    def image(self, i, state):
        return b"".join(b for g, b in self.streams[i] if not g or (abs(g) in state) == (g > 0))

    def verify(self, start, end, steps):
        """Replay on all original staged clauses, including agreements and reversals."""
        require((start | end) <= self.rep.keys() and valid(start, self.clauses))
        seen = Counter()
        state = set(start)
        visits = payload = peak = 0
        work = Work()
        digest = sha256()
        for step in steps:
            require(step and step <= self.rep.keys())
            affected = {self.locations[i] for i in step}
            require(len(affected) <= 2)
            target = state ^ step
            work.charge("rows", len(self.clauses))
            require(valid(target, self.clauses))
            digest.update(b"\n")
            for i in sorted(affected):
                after = self.image(i, target)
                require(after != self.image(i, state))
                work.charge("payload", len(after), 1024**3)
                digest.update(i.to_bytes(4, "big") + sha256(after).digest())
                payload += len(after)
            visits += len(affected)
            peak = max(peak, len(affected))
            seen.update(step)
            state = target
        require(state == end)
        delta = start ^ end
        temporary = seen.keys() - delta
        require(temporary <= self.helpers)
        require(all(seen[i] == 1 for i in delta) and all(seen[i] == 2 for i in temporary))
        return dict(batches=len(steps), visits=visits, peak=peak, temporary=sorted(temporary),
                    payload=payload, trace=digest.hexdigest())

    def between(self, start, end):
        a, b = [{self.rep[x] for x in s} for s in (start, end)]
        require(self.expand(a) == start and self.expand(b) == end)
        work = Work()
        steps, size = route(a, b, self.labels, self.rules, PLAN, HINTS, work)
        moves = [self.expand(step) for step in steps]
        return dict(self.verify(start, end, moves), groups=size, reads=work["read"]), moves


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--ranks", type=int, nargs=2, metavar=("START", "END"))
    parser.add_argument("--moves", action="store_true")
    args = parser.parse_args()
    router = Detour(*(read_snapshot(ref) for ref in REFS))
    if args.ranks:
        pairs = {"indexed": tuple(router.indexed(i) for i in args.ranks)}
    else:
        pairs = {"donors": (set(), set(router.rep)), "seven": (FIRST, SECOND),
                 "near": (router.indexed(0), router.indexed(10**12)), "identity": (FIRST, FIRST)}
    results = {}
    for key, pair in pairs.items():
        results[key], moves = router.between(*pair)
        if args.moves:
            results[key]["moves"] = list(map(sorted, moves))
    print(json.dumps(results, sort_keys=True))


if __name__ == "__main__":
    main()
