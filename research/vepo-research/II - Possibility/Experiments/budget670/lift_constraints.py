"""Encode exact caller equality and actual changed-file costs in flip coordinates."""

from collections import defaultdict, deque

from attached_rules import TRUE
from migration_check import require
from repair_rules import holds, labels


PATH, BYTE, FLIP = (1, 0, 0), (0, 1, 0), (0, 0, 1)


def constraints(model, rows, observed, chunks, work):
    """Every true variable has a nonzero nonnegative cost vector."""
    require(all(type(i) is int and 0 < i < TRUE for i in model))
    require(all(type(v) is bool for v in model.values()))
    cnf = set()

    def add(row):
        work.charge("input", len(row), 2000000)
        if TRUE in row or any(-t in row for t in row):
            return
        cnf.add(frozenset(-t if model[abs(t)] else t for t in row if t != -TRUE))

    for row in rows:
        add(row)
    active = labels(model, observed)
    for j, pair in observed.items():
        if j in active:
            for t in pair:
                add((t,))
        else:
            add(tuple(-t for t in pair))

    # Occurrences sharing a path and activity condition change together.
    groups = defaultdict(int)
    for path, pair, size in chunks:
        require(type(size) is int and size > 0)
        work.charge("chunk_terms", 1+len(pair), 1000000)
        terms = set(pair) - {TRUE}
        if not terms or -TRUE in terms or any(-t in terms for t in terms):
            continue
        activity = frozenset(-abs(t) if holds(model, t) else abs(t) for t in terms)
        groups[path, activity] += size

    costs = {i: FLIP for i in model}
    start = max(model, default=0)+1
    paths = {p: i for i, p in enumerate(sorted({p for p, _ in groups}), start)}
    costs.update({i: PATH for i in paths.values()})
    for i, ((path, terms), size) in enumerate(groups.items(), start+len(paths)):
        # If initially active, any lost literal triggers the flag.
        # Otherwise all literals must become true to trigger it.
        if max(terms) < 0:
            cnf.update(frozenset((t, i)) for t in terms)
        else:
            cnf.add(frozenset({-t for t in terms} | {i}))
        cnf.add(frozenset((-i, paths[path])))
        costs[i] = (0, size, 0)
    work.charge("literals", sum(map(len, cnf)), 2000000)
    return frozenset(cnf), costs


def reachable(rows, work):
    """Clearing every unreachable flip preserves satisfaction and improves any affected cost."""
    unmet = {}
    watch = defaultdict(list)
    queue = deque()
    for row in rows:
        work.charge("index", len(row))
        required = [-i for i in row if i < 0]
        for i in required:
            watch[i].append(row)
        unmet[row] = len(required)
        if not required:
            queue.append(row)
    live, active = set(), set()
    while queue:
        row = queue.popleft()
        active.add(row)
        work.charge("forward", len(row))
        for i in row:
            if i < 0 or i in live:
                continue
            live.add(i)
            work.charge("forward", len(watch[i]))
            for other in watch[i]:
                unmet[other] -= 1
                if not unmet[other]:
                    queue.append(other)
    return frozenset(active)


def restrict(rows, pins, work):
    fixed = set()
    while pins:
        if any(-t in pins or -t in fixed for t in pins):
            return None
        fixed.update(pins)
        opposite = {-t for t in pins}
        residual = set()
        for row in rows:
            work.charge("scan", len(row))
            if not row.isdisjoint(pins):
                continue
            new = row - opposite
            if not new:
                return None
            residual.add(new)
        rows = frozenset(residual)
        pins = {t for row in rows if len(row) == 1 for t in row}
    return frozenset(i for i in fixed if i > 0), rows


def components(rows, work):
    incident = defaultdict(list)
    for row in rows:
        work.charge("component", len(row))
        for t in row:
            incident[abs(t)].append(row)
    seen = set()
    for i in sorted(incident):
        if i in seen:
            continue
        cluster = set()
        stack = [i]
        while stack:
            j = stack.pop()
            if j in seen:
                continue
            seen.add(j)
            for row in incident[j]:
                if row not in cluster:
                    cluster.add(row)
                    stack.extend(map(abs, row))
        yield frozenset(cluster)
