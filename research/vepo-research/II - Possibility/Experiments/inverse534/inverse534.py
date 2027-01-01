"""Invert attached item bytes by prefix parsing and canonical completion."""

from attachment_check import ROOT
from migration_check import require
from visit_route import targets


def parse(stream, buf, work):
    """Invert a locally injective stream of distinct single-use switches."""
    states = {0: 0}
    for guard, chunk in stream:
        work.charge("parse", len(states), 2_000_000)
        digit = 1 << abs(guard)
        nxt = {}
        for i, mask in states.items():
            work.charge("compare", min(len(chunk), len(buf)-i))
            if guard:
                require(i not in nxt)
                nxt[i] = mask | digit if guard < 0 else mask
            if buf.startswith(chunk, i):
                j = i + len(chunk)
                require(j not in nxt)
                nxt[j] = mask | digit if guard > 0 else mask
        states = nxt
    require(len(buf) in states)
    mask = states[len(buf)]
    return {abs(g): bool(mask >> abs(g) & 1) for g, _ in stream if g}


def observe(paths, files, work):
    """Visit conventional roots and requested children once each."""
    stack = [p for p in paths if ROOT.fullmatch(p)]
    result = {}
    known = set(paths)
    while stack:
        p = stack.pop()
        if p in result:
            continue
        buf = files.get(p, b"")
        if not buf:
            require(ROOT.fullmatch(p))
            continue
        work.charge("observed", len(buf))
        result[p] = buf
        for choices in targets(p, buf):
            matches = known.intersection(choices)
            require(len(matches) == 1)
            stack.extend(matches)
    return result


def satisfies(row, model):
    return any(model[abs(i)] == (i > 0) for i in row)


def lift(atlas, model, archive):
    """Undo existential resolution using just the positive parent clauses."""
    values = model.copy()
    for i, positive in reversed(archive):
        values[i] = False
        values[i] = any(not satisfies(c, values) for c in positive)
    full = {i: values[j] for i, j in atlas.rep.items()}
    atlas.validate(full)
    return full


def invert(atlas, files, source, steps, archive, work):
    """Reject an invalid map after exact reconstruction, including its paths."""
    require(type(files) is dict and len(files) <= len(atlas.paths))
    require(all(type(p) is str and type(b) is bytes and b for p, b in files.items()))
    require(sum(map(len, files.values())) <= 16_000_000)
    values = {}
    for p, stream in zip(atlas.paths, atlas.streams, strict=True):
        if p in files or ROOT.fullmatch(p):
            for i, bit in parse(stream, files.get(p, b""), work).items():
                j = atlas.rep[i]
                require(j in source and values.setdefault(j, bit) == bit)
    x = {j: values.get(j, False) for j in source}
    for t, rules in steps:
        if abs(t) not in values:
            x[abs(t)] = any(not satisfies(row, x) for row in rules) == (t > 0)
    full = lift(atlas, x, archive)
    require(observe(atlas.paths, atlas.materialize(full), work) == files)
    return x, full

