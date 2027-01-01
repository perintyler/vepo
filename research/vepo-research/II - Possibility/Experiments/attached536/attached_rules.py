"""Project the pinned item family onto attachments and choose unique completions."""

from collections import defaultdict
from functools import cache
from itertools import product
from math import prod

from attachment_check import ROOT, SOURCE
from guarded_reach import Diagram
from migration_check import require
from source_ordinal import quotient
from visit_route import targets


TRUE = 900000


def project(hidden, clauses, work):
    """Resolve away unobserved paths. Save positive rows for witness recovery."""
    rows = set(clauses)
    incident = defaultdict(set)
    for c in rows:
        for i in c:
            incident[i].add(c)

    def cost(v):
        a, b = len(incident[v]), len(incident[-v])
        return a*b, a+b, v

    archive = []
    pending = set(hidden)
    while pending:
        work.charge("ranking", len(pending))
        v = min(pending, key=cost)
        pending.remove(v)
        positive, negative = sorted(incident[v]), sorted(incident[-v])
        archive.append((v, positive))
        work.charge("resolution", len(positive)*len(negative), 2000000)
        for c in positive + negative:
            rows.remove(c)
            for i in c:
                incident[i].remove(c)
        for a in positive:
            for b in negative:
                r = (set(a) | set(b)) - {v, -v}
                work.charge("literals", len(r))
                if any(-j in r for j in r):
                    continue
                require(r and len(rows) < 400000)
                c = tuple(sorted(r))
                rows.add(c)
                for i in c:
                    incident[i].add(c)
    return sorted(rows), archive


def forest(atlas):
    paths = set(atlas.paths)
    occurrences = defaultdict(set)
    parents = defaultdict(set)
    for p, stream in zip(atlas.paths, atlas.streams, strict=True):
        if SOURCE.fullmatch(p):
            for g, chunk in stream:
                i = (1 if g > 0 else -1) * atlas.rep[abs(g)] if g else 0
                if i:
                    occurrences[abs(i)].add(p)
                for candidates in targets(p, chunk):
                    child, = paths.intersection(candidates)
                    parents[child].add((p, i))
    return occurrences, parents


def visibility(occurrences, parents, last):
    """Use ordinary clauses for counting and ordered diagrams for implications."""
    dag = Diagram(last)
    values = {i: dag.literal(i) for i in sorted(occurrences)}
    values[TRUE] = 1
    gates = {}
    memo = {}

    def either(literals):
        row = set(literals) - {-TRUE}
        if not row:
            return -TRUE
        if TRUE in row or any(-v in row for v in row):
            return TRUE
        if len(row) == 1:
            return next(iter(row))
        key = tuple(sorted(row))
        if key not in memo:
            j = last + len(gates) + 1
            require(j < TRUE)
            memo[key] = j
            gates[j] = key
        return memo[key]

    @cache
    def reach(p):
        if ROOT.fullmatch(p):
            return TRUE
        edges = defaultdict(list)
        for parent, g in sorted(parents[p]):
            edges[parent].append(g or TRUE)
        require(edges)
        return either(-either((-reach(a), -either(lits))) for a, lits in edges.items())

    @cache
    def negate(q):
        if q < 2:
            return 1-q
        i, lo, hi = dag.nodes[q]
        return dag.make(i, negate(lo), negate(hi))

    def value(i):
        return values[i] if i > 0 else negate(values[-i])

    active = {i: either(reach(p) for p in sorted(occurrences[i])) for i in sorted(occurrences)}
    for j, row in gates.items():
        q = 0
        for i in row:
            q = dag.apply(q, value(i), True)
        values[j] = q
    hide = {i: value(-g) for i, g in active.items()}
    return active, gates, dag, hide


def order_rules(rows, dag, hide, work):
    """Orient each pivot so its opposing demands are determined when hidden."""
    live = {v for v, q in hide.items() if q}
    support = defaultdict(list)
    for c in rows:
        for i in c:
            if abs(i) in live:
                support[i].append(tuple(j for j in c if i != j))
    pure = set()
    ordered = []

    def safe(t):
        for c in support[t]:
            work.charge("tests", len(c))
            q = hide[abs(t)]
            for i in c:
                if abs(i) not in live:
                    q = dag.apply(q, dag.literal(-i))
                if i in pure:
                    q = dag.apply(q, visible(abs(i)))
            if any(abs(i) in live and dag.apply(q, hide[abs(i)]) for i in c):
                return False
        return True

    @cache
    def complement(q):
        if q < 2:
            return 1-q
        i, lo, hi = dag.nodes[q]
        return dag.make(i, complement(lo), complement(hi))

    def visible(v):
        return complement(hide[v])

    while live:
        batch = []
        for i in sorted(live):
            for t in sorted((i, -i), key=lambda t: sum(1+len(c) for c in support[t])):
                if safe(t):
                    batch.append(t)
                    break
        require(batch)
        work.charge("rounds", 1)
        for t in batch:
            live.remove(abs(t))
            if not support[t]:
                pure.add(-t)
            ordered.append(t)

    # Even a nonempty support may be impossible given earlier defaults.
    pure.clear()
    rules = []
    for t in ordered:
        possible = []
        for c in support[t]:
            q = hide[abs(t)]
            for i in c:
                if i in pure:
                    q = dag.apply(q, visible(abs(i)))
                q = dag.apply(q, dag.literal(-i))
                if not q:
                    break
            if q:
                possible.append(c)
        if not possible:
            pure.add(-t)
        rules.append((t, possible))
    return rules


def fixed_points(rows, active, gates, rules):
    """On legal inputs, a hidden true pivot needs a forcing clause."""
    clauses = set(rows)
    for v, args in gates.items():
        clauses.add(tuple(sorted((-v, *args))))
        for i in args:
            clauses.add(tuple(sorted((v, -i))))
    for t, support in rules:
        require(prod(map(len, support)) <= 50)
        for choice in product(*support):
            c = {active[abs(t)], -t} | {-i for i in choice}
            if not any(-i in c for i in c):
                clauses.add(tuple(sorted(c)))
    return sorted(clauses)


def derive(atlas, work):
    rep, reduced = quotient(atlas.ids, atlas.clauses, work)
    require(rep == atlas.rep)
    variables = set(rep.values())
    occ, parents = forest(atlas)
    source = set(occ)
    rows, archive = project(variables - source, reduced, work)
    active, gates, dag, hide = visibility(occ, parents, max(variables))
    rules = order_rules(rows, dag, hide, work)
    clauses = fixed_points(rows, active, gates, rules)
    return source, gates, clauses, rules, archive

