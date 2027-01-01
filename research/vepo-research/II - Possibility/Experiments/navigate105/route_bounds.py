"""Verify the worst number of distinct addresses used by a single query."""

from collections import Counter, deque

from dictionary_proof import CONTROLS
from guarded_reach import digit, union
from products import bits
from trace_index import correction


def charge(work, key, n):
    work[key] += n
    if work["entries"] + work["augment"] > 20_000_000:
        raise OverflowError("matching budget")


def matching(rows, work):
    owner = {}

    def augment(i, seen):
        for word in rows[i]:
            charge(work, "augment", 1)
            if word in seen:
                continue
            seen.add(word)
            if word not in owner or augment(owner[word], seen):
                owner[word] = i
                return True
        return False

    return sum(augment(i, set()) for i in range(len(rows)))


def prove(table, goal, work):
    """Rows list possible (need, correction) pairs on local coordinates."""
    work["states"] += 1
    charge(work, "entries", sum(len(row) for _, row in table))
    choices = [sorted({c for _, c in row}) for _, row in table]
    if matching(choices, work) <= goal:
        return
    weights = Counter()
    for (mask, _), words in zip(table, choices, strict=True):
        if len(words) > 1:
            for b in bits(mask):
                weights[b] += len(words) - 1
    if not weights:
        raise ValueError("matching bound exceeds claimed maximum")
    b = max(weights, key=lambda j: (weights[j], -j))
    for value in (0, b):
        child = [(m & ~b, [(s, c) for s, c in row if not m & b or s & b == value])
                 for m, row in table]
        prove(child, goal, work)


def tables(t, plans, z):
    """z is the XOR change to set file 79 when normalization is requested."""
    toggles = z ^ sum(b for b, row in t.forms.items() if row & z)
    table = [(0, [(0, 0)])]  # The direct route.
    for normalize, steps in sorted(plans):
        mask = union(rhs for _, _, rhs in steps)
        assert mask.bit_count() <= 9
        entries = []
        s = mask
        while True:
            delta = correction(steps, s ^ toggles if normalize else s)
            entries.append((s, delta ^ z if normalize else delta))
            if not s:
                break
            s = (s-1) & mask
        table.append((mask, entries))
    return table


def upper(t, goal):
    work = Counter()
    plans = [set() for _ in range(1 << len(CONTROLS) if t.cells else 1)]
    exceptions = Counter()
    if t.cells:
        # The conditional offsets in fill do not depend on digit 79.
        assert not t.d.supports[t.primary_reads[59]] & digit(79)
    for (_, k), p in t.plans.items():
        if p is None:
            exceptions[k] += 1
        else:
            assert t.cells or not p[0]
            plans[k].add(p)
    for k, items in enumerate(plans):
        for z in ((0, digit(79)) if t.cells else (0,)):
            work["slices"] += 1
            prove(tables(t, items, z), goal - exceptions[k], work)
    return work


def direct(t, graph, masks, x):
    """Independent concrete trace masks by reverse propagation on active arcs."""
    reverse = [[] for _ in graph]
    for i, edges in enumerate(graph):
        t.d.charge(len(edges))
        for j, v in edges:
            if not v or bool(x & digit(abs(v))) == (v > 0):
                reverse[j].append(i)
    result = masks.copy()
    queue = deque(range(len(result)))
    while queue:
        j = queue.popleft()
        t.d.charge(len(reverse[j]))
        for i in reverse[j]:
            if result[j] & ~result[i]:
                result[i] |= result[j]
                queue.append(i)
    return result


def verify_maximum(t, graph, masks, witness, goal):
    work = upper(t, goal)
    required = direct(t, graph, masks, witness)
    seen = {}
    for name, i in t.ids.items():
        j = t.route(name, witness)
        if j not in seen:
            seen[j] = t.anchor(j)
            assert t.address(seen[j]) == j
        assert not (witness ^ seen[j]) & required[i]
    assert len(seen) == goal
    return work
