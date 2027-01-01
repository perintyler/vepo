"""Derive whole-file constraints and partition by the actual spelling dictionary."""

from collections import Counter, defaultdict
from functools import reduce
from operator import or_

from item_family import relation
from joint_profile import recover
from line_edits import read_snapshot
from ordinal_rules import reduce_clauses
from spelling_cost import bits, subsets
from spelling_source import require
from visit_proof import components, implications
from visit_route import REFS


def quotient(variables, clauses, work):
    """Substitution may reveal further equivalences, including binary cycles."""
    rep = {i: i for i in variables}
    while True:
        graph = implications(variables, clauses, work)
        step = {i: min(row) for row in components(graph, work) for i in row}
        if all(i == j for i, j in step.items()):
            return rep, reduce_clauses(variables, clauses, work)
        rep = {i: step[j] for i, j in rep.items()}
        variables = set(step.values())
        reduced = set()
        for clause in clauses:
            row = {step[v] if v > 0 else -step[-v] for v in clause}
            if not any(-i in row for i in row):
                reduced.add(tuple(sorted(row)))
        clauses = sorted(reduced)


def partition(variables, clauses, work):
    """Produce disjoint (required ones, free) masks on representative bits."""
    def visit(rows, free, on):
        work.charge("nodes", 1, 400000)
        if not rows:
            work.charge("cubes", 1, 100000)
            yield on, free
            return
        size = min(map(len, rows))
        if not size:
            return
        work.charge("prop", sum(map(len, rows)))
        freq = Counter(abs(i) for row in rows if len(row) == size for i in row)
        j = min(freq, key=lambda j: (-freq[j], j))
        bit = 1 << (j-1)
        for g in (-j, j):
            child = [tuple(x for x in row if x != -g) for row in rows if g not in row]
            yield from visit(child, free ^ bit, on | bit if g > 0 else on)

    return list(visit(clauses, sum(1 << (j-1) for j in variables), 0))


def domain(work):
    old, new = map(read_snapshot, REFS)
    paths = sorted(old.keys() | new.keys())
    flags = [p for p in paths if old.get(p, b"") != new.get(p, b"")]
    digit = {p: i+1 for i, p in enumerate(flags)}
    streams = [[(-digit[p], old.get(p, b"")), (digit[p], new.get(p, b""))]
               if p in digit else [(0, old[p])] for p in paths]
    clauses = relation(old, new, paths, streams, work)
    rep, residual = quotient(set(digit.values()), clauses, work)
    cubes = partition(set(rep.values()), residual, work)
    names, pairs, stable, values = recover()
    require(names == flags and len(rep) == 151)
    require(sum(1 << free.bit_count() for _, free in cubes) == 96018288871424)
    return flags, (pairs, stable, values, rep, cubes)


def setup(values, rep):
    pi = {1 << (i-1): 1 << (j-1) for i, j in rep.items()}
    weights = defaultdict(dict)
    for word, counts in values.items():
        row = Counter()
        for i, c in counts.items():
            row[pi[i] if i else 0] += c
        require(row[0] + sum(min(c, 0) for i, c in row.items() if i) >= 0)
        weights[len(word)][word] = dict(row)
    return pi, weights


def groups(table, model, projection, cubes, work):
    """Fix only the still-variable provider tests within each legal face."""
    def project(z):
        return reduce(or_, (projection[i] for i in bits(z)), 0)

    tests = [(key, project(a), project(b)) for key, (a, b) in model.logic.items()]
    fixed = table.fixed | sum(k for k, a, b in tests if a & b)
    tests = [(k, a, b) for k, a, b in tests if not a & b]
    out = defaultdict(list)
    for on, free in cubes:
        base = fixed
        residual = []
        for k, a, b in tests:
            if a & ~(on | free) or b & on:
                base |= k
            elif free & (a | b):
                residual.append((k, a & free, b & free))
        scope = reduce(or_, (a | b for _, a, b in residual), 0)
        work.charge("parts", 1 << scope.bit_count(), 2_000_000)
        work.charge("keytests", len(residual) << scope.bit_count())
        for x in subsets(scope):
            d = base | sum(k for k, a, b in residual if a & ~x or b & x)
            out[d].append((on | x, free ^ scope))
    return out

