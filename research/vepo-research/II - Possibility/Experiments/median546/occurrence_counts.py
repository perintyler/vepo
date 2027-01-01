"""Count each labelled byte occurrence once per distinct attached observation."""

from collections import Counter, defaultdict
from functools import cache
import gc

from attached_rules import TRUE, forest
from attachment_check import ROOT, SOURCE
from migration_check import require
from order_blocks import Work
from ordinal_diagram import compile_index
from ordinal_rules import simplify
from reverse_counts import joints
from source_ordinal import digest


def terms(a):
    """Emit path, chunk index, reach literal, guard and byte length."""
    _, parents = forest(a.atlas)
    gates = {r: j for j, r in a.gates.items()}

    def either(lits):
        s = set(lits) - {-TRUE}
        if not s:
            return -TRUE
        if TRUE in s or any((-i in s for i in s)):
            return TRUE
        if len(s) == 1:
            return next(iter(s))
        return gates[tuple(sorted(s))]

    @cache
    def reach(p):
        if ROOT.fullmatch(p):
            return TRUE
        E = defaultdict(list)
        for parent, g in parents[p]:
            E[parent].append(g or TRUE)
        require(E)
        return either((-either((-reach(parent), -either(L))) for parent, L in E.items()))

    for p, s in zip(a.atlas.paths, a.atlas.streams):
        if not SOURCE.fullmatch(p):
            continue
        r = reach(p)
        for t, (g, b) in enumerate(s):
            if not b:
                continue
            i = (1 if g > 0 else -1) * a.atlas.rep[abs(g)] if g else TRUE
            yield (p, t, r, i, len(b))


def scopes(T):
    return {tuple(sorted([abs(r), abs(i)])) for p, t, r, i, b in T
            if TRUE not in (abs(i), abs(r)) and abs(i) != abs(r)}


def zero(cases, C):
    cert = {}
    for c in C:
        if len(c) != 2:
            continue
        v = tuple(sorted(map(abs, c)))
        if v in cases:
            cert[v] = tuple((-i for i in sorted(c, key=abs)))
    return cert


def with_zero(a, b, N, x, y):
    if x > 0 and y > 0:
        return 0
    if x > 0:
        return a
    if y > 0:
        return b
    return a + b - N


def frequency(N, M, D, r, g):
    """Count a signed conjunction using singleton and positive pair counts."""

    def singleton(t):
        if abs(t) == TRUE:
            return N if t > 0 else 0
        return M[t] if t > 0 else N - M[-t]

    if r == TRUE or r == g:
        return singleton(g)
    if g == TRUE:
        return singleton(r)
    if r == -g or -TRUE in (r, g):
        return 0
    joint = D[tuple(sorted((abs(r), abs(g))))]
    if r < 0:
        joint = M[abs(g)] - joint
    if g < 0:
        joint = singleton(r) - joint
    require(max(0, singleton(g) + singleton(r) - N) <= joint <= min(singleton(g), singleton(r)))
    return joint


def intervals(leaves):
    """Keep the original order after adding a few bounded memory splits."""
    schedule = {
        8: [(1873,), (-1873, 961), (-1873, -961)],
        11: [(2167, 1884), (2167, -1884), (-2167,)],
        13: [(2167,), (-2167,)],
    }
    for j, (_, pinned, clauses, order) in enumerate(leaves):
        for path in schedule.get(j, [()]):
            more, rows = simplify(clauses, path, Work())
            fixed = set(pinned) | more
            ids = set(map(abs, fixed))
            yield j, ids, fixed, rows, [v for v in order if v not in ids]


def frequencies(a):
    """Return occurrences with exact counts and per-operation work totals."""
    chunks = list(terms(a))
    pairs = scopes(chunks)
    missing = zero(pairs, a.clauses)
    queries = pairs - missing.keys()
    counts, sizes, work = Counter(), Counter(), Work()
    for j, ids, fixed, clauses, order in intervals(a.leaves):
        gc.collect()
        forward, reverse = Work(), Work()
        active = {v for v in queries if not ids.intersection(v)}
        index = compile_index(set(order), clauses, order, forward)
        n = index[0]
        z = joints(clauses, order, index, reverse, active)
        del index
        for i in fixed:
            z[abs(i)] = n if i > 0 else 0
        for i, k in queries - active:
            z[i, k] = min(z[i], z[k])
        counts.update(z)
        sizes[j] += n
        work.charge("forward", forward["apply"])
        work.charge("reverse", reverse["apply"])
        for key in ("divide", "sum", "cells"):
            work.charge(key, reverse[key])
        work["peak"] = max(work["peak"], reverse["peak"], forward["peak"])

    require(tuple(sizes[j] for j in range(len(a.leaves))) == a.sizes)
    single = {i: counts[i] for i in a.source | a.gates.keys()}
    for (i, j), (x, y) in missing.items():
        counts[i, j] = with_zero(single[i], single[j], a.total, x, y)
    require(set(counts) == set(single) | pairs)
    joint = {v: counts[v] for v in pairs}
    result = [(p, t, r, g, b, frequency(a.total, single, joint, r, g))
              for p, t, r, g, b in chunks]
    require(digest(single) == "c14eada47a7bf3ff0339eadb3f27d937fea8af4ac22f61aaef93426dfb57831c")
    require(digest(sorted(joint.items())) == "bca1f84ea43c8c154fd0a0ef319ab522a8315b8ca5d512c8728a537c1c382d33")
    require(digest(result) == "e2570a5fbb646117dc5564baa8999167fcf6cb439d596e1bc2cd459ded8b0e47")
    return result, work
