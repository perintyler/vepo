"""Invert attached item bytes by prefix parsing and canonical completion."""

from attachment_check import ROOT
from migration_check import require
from visit_route import targets


def parse(stream, buf, work):
    """Invert an injective stream using all matching line offsets in parallel."""
    if all(not g for g, _ in stream):
        require(buf == b"".join(b for _, b in stream))
        return {}
    require(not buf or buf.endswith(b"\n"))
    length = buf.count(b"\n")
    total = sum(b.count(b"\n") for _, b in stream)
    require(length <= total)
    width = (length + 64) // 64
    work.charge("pattern_lanes", width * total)
    work.charge("input_lanes", width * length)
    work.charge("chunk_lanes", width * len(stream))
    end = {}
    for i, line in enumerate(buf.split(b"\n")[:-1], 1):
        end[line] = end.get(line, 0) | (1 << i)
    positions = 1
    saved = []
    for g, chunk in stream:
        require(chunk.endswith(b"\n"))
        rows = chunk.split(b"\n")[:-1]
        before = positions
        for line in rows:
            positions = (positions << 1) & end.get(line, 0)
            if not positions:
                break
        saved.append((g, before, len(rows)))
        if g:
            positions |= before
    require(positions >> length & 1)
    model = {}
    for g, before, size in reversed(saved):
        take = not g or not (before >> length & 1)
        if g:
            model[abs(g)] = take == (g > 0)
        if take:
            length -= size
        require(length >= 0 and before >> length & 1)
    require(length == 0)
    return model


def observe(paths, files, work):
    """Visit conventional roots and requested children once each."""
    return _observe(paths, files, work, targets)


def _observe(paths, files, work, candidates):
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
        for choices in candidates(p, buf):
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
