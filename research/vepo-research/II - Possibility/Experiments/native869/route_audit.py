"""Audit one concrete path, sharing complete file parses across its boundaries."""

from collections import Counter, defaultdict
from functools import cache

from attached_inverse import _observe, lift, observe
from effect_spectrum import Budget
from migration_check import require
from repair_rules import labels, toggle
from rust_observations import parse
from source_space import shapes
from visit_route import targets


class Files:
    """Materialize only requested streams. Retain indices for occurrence checks."""

    def __init__(self, streams, full, store, work):
        self.streams, self.full = streams, full
        self.store, self.work = store, work
        self.indices = {}

    def get(self, path, default):
        if path not in self.streams:
            return default
        stream = self.streams[path]
        self.work.charge("scan", len(stream))
        selected = tuple(j for j, (g, b) in enumerate(stream)
                         if b and (not g or self.full[abs(g)] == (g > 0)))
        self.indices[path] = selected
        key = path, selected
        if key not in self.store:
            self.work.charge("materialized", sum(len(stream[j][1]) for j in selected))
            self.store[key] = b"".join(stream[j][1] for j in selected)
        return self.store[key]


def audit(problem, inventory, images, route, middle, steps, split, callers):
    work = Budget()
    a = problem.a
    atlas = a.atlas
    streams = dict(zip(atlas.paths, atlas.streams, strict=True))
    store, unique = {}, {}
    states = []
    counts = Counter()
    obs = {i: (r, g) for i, (_, _, r, g, _, _) in enumerate(problem.chunks)}

    @cache
    def candidates(path, buf):
        return tuple(targets(path, buf))

    x = route.start
    previous = labels(x, callers)
    for step in range(len(steps)+1):
        work.charge("states", len(x)+len(obs), 2000000)
        full = lift(atlas, {i: x[i] for i in a.source}, a.archive)
        files = Files(streams, full, store, work)
        layout = defaultdict(list)
        for j in sorted(labels(x, obs)):
            path, pos, _, _, size, _ = problem.chunks[j]
            layout[path].append(pos)
            work.charge("logical", size, 300000000)
        work.charge("visits", len(layout), 2000000)
        image = _observe(atlas.paths, files, Budget(), candidates)
        require(image.keys() == layout.keys())
        for path, buf in image.items():
            require(files.indices[path] == tuple(layout[path]))
            unique.setdefault(buf, len(unique))
        if step in (0, split, len(steps)):
            require(image == observe(atlas.paths, atlas.materialize(full), Budget()))
        if step == 0:
            require(image == images[0])
        if step == len(steps):
            require(image == images[1] and x == route.end)
        if step == split:
            require(x == middle)
            direct, report = problem.audit(inventory, x)
            require(direct == image)
        current = labels(x, callers)
        counts["caller_changes"] += len(previous ^ current)
        previous = current
        states.append((x, image))
        work.charge("live", 128)
        if step < len(steps):
            x = toggle(x, steps[step])

    buffers, table = list(unique), {}
    for j in range(0, len(buffers), 8):
        batch = buffers[j:j+8]
        require(all(code >= 0 for code in shapes(inventory.binary, batch, work)))
        table.update(zip(batch, parse(inventory.binary, batch, work), strict=True))
        work.charge("live", 128)

    def lookup(binary, batch, _):
        require(binary == inventory.binary)
        return [table[b] for b in batch]

    distinct = set()
    for x, image in states:
        distinct.add(tuple(sorted((p, unique[b]) for p, b in image.items())))
        counts.update(inventory._verify(inventory.binary, image, x, lookup))
        work.charge("live", 128)
    return dict(work=work, middle=report, versions=len(buffers), boundaries=len(states),
                images=len(distinct), checks=counts)
