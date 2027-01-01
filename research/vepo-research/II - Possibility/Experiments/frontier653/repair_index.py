"""Factor the constraints and compile queries over promised old models."""

from collections import Counter, defaultdict
from dataclasses import dataclass, field

from migration_check import require
from preference_cores import simplify_units
from price_pruning import TRUE, refuted
from repair_cover import cover, leq, propagate, threats
from repair_rules import scope, toggled


@dataclass
class Part:
    rows: list = field(default_factory=list)
    guards: list = field(default_factory=list)
    callers: dict = field(default_factory=dict)
    chunks: list = field(default_factory=list)


@dataclass
class Index:
    guards: list
    table: dict
    paths: set
    feasible_bits: set
    price_bits: set
    incomparable: bool


def partition(rows, guards, callers, chunks, work):
    """A component without guards has the unique optimal edit of doing nothing."""
    result = simplify_units(rows, work)
    if result is None:
        return None
    fixed, clauses = result
    fixed.add(TRUE)
    residual = [tuple(t for t in g if -t not in fixed)
                for g in guards if fixed.isdisjoint(g)]
    if any(not g for g in residual):
        return None

    def reduce_term(row):
        if any(-t in fixed for t in row):
            return ()
        return tuple(t for t in row if t not in fixed)

    obs = {j: reduce_term(r) for j, r in callers.items()}
    terms = [(p, reduce_term(r), n) for p, r, n in chunks]
    parent = {}

    def root(i):
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i

    for row in [*clauses, *residual, *obs.values(), *(r for _, r, _ in terms)]:
        work.charge("merge", len(row), 2000000)
        for t in row:
            i = abs(t)
            parent.setdefault(i, i)
            a, b = root(i), root(abs(row[0]))
            parent[max(a, b)] = min(a, b)

    def key(row):
        return root(abs(row[0])) if row else None

    parts = {key(g): Part() for g in residual}
    for r in clauses:
        if key(r) in parts:
            parts[key(r)].rows.append(r)
    for g in residual:
        parts[key(g)].guards.append(g)
    for j, r in obs.items():
        if key(r) in parts:
            parts[key(r)].callers[j] = r
    for p, r, n in terms:
        if key(r) in parts:
            parts[key(r)].chunks.append((p, r, n))
    return list(parts.values())


def forbidden(old, fixed, tests, work):
    """Remove equivalent violations one at a time to preserve their disjunction."""
    terms = {tuple(sorted({t for t in r if t not in fixed}))
             for _, r, _ in tests if all(-t not in fixed for t in r)}
    terms = sorted(terms, key=lambda r: (len(r), r))
    if len(terms) > 4096:
        raise OverflowError("too many violations")
    blocked = refuted(old, terms, work)
    left = [r for r, b in zip(terms, blocked, strict=True) if not b]
    for r in reversed(left.copy()):
        others = [tuple(-t for t in d) for d in left if d != r]
        if refuted(old+others, [r], work)[0]:
            left.remove(r)
    return left


def interval(feasible, mask, items, work):
    """Price bounds for the optional mask-only query."""
    missing = defaultdict(list)
    for p, row, _ in items:
        missing[p].append(tuple(-t for t in row))
    count = sum(refuted(feasible+r, [()], work)[0] for r in missing.values())
    lo = len(mask), count, sum(n for _, r, n in items if not r)
    hi = len(mask), len(missing), sum(n for _, _, n in items)
    return lo, hi


def compile_part(part, shared, work):
    rows, guards = part.rows, part.guards
    plan = cover(rows, guards, part.callers, part.chunks, shared, work)
    gates = [g for g in guards if any(g in bad for bad in plan)]
    index = Index(gates, {}, set(), set(), set(), True)
    for g in gates:
        index.feasible_bits.update(scope(g))
    for bad, edits in plan.items():
        old = rows+[g for g in guards if g not in bad]+[(-t,) for g in bad for t in g]
        fixed = propagate(old, set(), work)
        require(fixed is not None)
        index.table[bad] = []
        boxes = []
        for mask in sorted(edits, key=lambda m: (len(m), sorted(m))):
            work.charge("specialize", len(rows)+len(guards)+len(part.callers)+len(part.chunks))
            tests = threats(rows+guards, part.callers, mask)
            reject = forbidden(old, fixed, tests, work)
            feasible = old+[tuple(-t for t in r) for r in reject]
            given = propagate(feasible, set(), work)
            if given is None:
                continue
            for r in reject:
                index.feasible_bits.update(scope(r))
            items = []
            for p, r, n in part.chunks:
                if mask.isdisjoint(scope(r)):
                    continue
                # Touched conjunctions cannot be active at both endpoints.
                for endpoint in (r, toggled(r, mask)):
                    if any(-t in given for t in endpoint):
                        continue
                    term = tuple(t for t in endpoint if t not in given)
                    index.price_bits.update(scope(term))
                    index.paths.add(p)
                    items.append((p, term, n))
            work.charge("terms", len(items)+len(reject)+1, 2000000)
            index.table[bad].append((mask, reject, items))
            if len(edits) > 1:
                boxes.append(interval(feasible, mask, items, work))
        work.charge("boxes", len(boxes)**2)
        if any(i != j and leq(lo, hi)
               for i, (lo, _) in enumerate(boxes) for j, (_, hi) in enumerate(boxes)):
            index.incomparable = False
    return index


def build(rows, guards, callers, chunks, work):
    parts = partition(rows, guards, callers, chunks, work)
    if parts is None:
        return None
    counts = Counter(p for part in parts for p in {p for p, _, _ in part.chunks})
    shared = {p for p, count in counts.items() if count > 1}
    return [compile_part(part, shared, work) for part in parts]


def can_skip_prices(indices):
    paths = set()
    choices = 0
    for index in indices:
        if not index.incomparable or not paths.isdisjoint(index.paths):
            return False
        paths.update(index.paths)
        choices += any(len(options) > 1 for options in index.table.values())
    return choices <= 1
