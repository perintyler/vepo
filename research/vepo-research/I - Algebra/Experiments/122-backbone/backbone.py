"""Project globally optimal schedules and combine only supported menus."""

from collections import Counter, defaultdict
from dataclasses import dataclass

from eliminate import solve, _index


@dataclass(frozen=True)
class Family:
    cost: int
    count: int
    # Each bag gives (jobs, pairs of assignment and global extension count).
    bags: tuple
    volume: int
    menus: int
    allowed: tuple
    choices: tuple
    dense: int
    local: int


def _products(rows, size, limit):
    if len(rows) > limit:
        raise OverflowError("local product limit")
    table = [tuple(1 << i for i in row) for row in sorted(rows)]
    for j in range(size):
        groups = defaultdict(int)
        for row in table:
            groups[row[:j] + row[j+1:]] |= row[j]
        table = []
        for key, bits in groups.items():
            if len(table) + (1 << bits.bit_count()) - 1 > limit:
                raise OverflowError("local product limit")
            s = bits
            while s:
                table.append(key[:j] + (s,) + key[j:])
                s = (s-1) & bits
    return table


def _project(batch, h, result):
    rank = {s.job: j for j, s in enumerate(result.tables)}
    local, children, reach = defaultdict(list), defaultdict(list), defaultdict(Counter)
    for a, b, w in batch.required:
        local[min((a, b), key=rank.get)].append((a, b, w))
    for s in result.tables:
        if s.boundary:
            children[min(s.boundary, key=rank.get)].append(s)
        else:
            reach[s.job][()] = result.count // s.rows[0][2]
    bags = {}
    for s in reversed(result.tables):
        v = s.job
        rows = {}
        for entry, outside in reach[v].items():
            labels = dict(zip(s.boundary, entry))
            value = s.rows[_index(s.boundary, labels, h)][0]
            for i in range(h):
                labels[v] = i
                loss = sum(w for a, b, w in local[v] if labels[a] >= labels[b])
                count = outside
                factors = []
                for c in children[v]:
                    cost, _, ways, _ = c.rows[_index(c.boundary, labels, h)]
                    loss += cost
                    count *= ways
                    factors.append((c, ways))
                if loss == value:
                    rows[(i, *entry)] = count
                    for c, ways in factors:
                        key = tuple(labels[j] for j in c.boundary)
                        reach[c.job][key] += count // ways
        if sum(rows.values()) != result.count:
            raise AssertionError("lost extensions")
        bags[v] = rows
    return children, bags


def freedom(batch, phases, *, limit=500_000):
    """Exact optimal support, counts and largest product, in batch.order."""
    result = solve(batch, phases, limit=limit)
    children, bags = _project(batch, phases, result)
    tables, projections = {}, []
    local = 0
    volume = menus = 1
    for step in result.tables:
        v = step.job
        scope = (v, *step.boundary)
        projections.append((scope, tuple(sorted(bags[v].items()))))
        table = {}
        boxes = _products(bags[v], len(scope), limit-local)
        local += len(boxes)
        for box in boxes:
            labels = dict(zip(scope, box))
            size = box[0].bit_count()
            count = 1
            for c in children[v]:
                key = tuple(labels[j] for j in c.boundary)
                if key not in tables[c.job]:
                    break
                s, n, _ = tables[c.job][key]
                size *= s
                count *= n
            else:
                key = box[1:]
                prev, old, label = table.get(key, (0, 0, None))
                if size > prev:
                    table[key] = size, count, box[0]
                elif size == prev:
                    table[key] = size, old + count, min(label, box[0])
        tables[v] = table
        if not step.boundary:
            s, n, _ = table[()]
            volume *= s
            menus *= n
    chosen = {}
    for step in reversed(result.tables):
        key = tuple(chosen[i] for i in step.boundary)
        chosen[step.job] = tables[step.job][key][2]
    allowed = tuple(tuple(i for i in range(phases) if chosen[v] >> i & 1) for v in batch.order)
    choices = tuple(tuple(sorted({row[0] for row in bags[v]})) for v in batch.order)
    return Family(result.worst, result.count, tuple(projections), volume, menus,
                  allowed, choices, result.candidates, local)
