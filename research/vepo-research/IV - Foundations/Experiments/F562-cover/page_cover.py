"""Two-batch inspection with shared endpoint pages."""

from collections import deque
from dataclasses import dataclass

from page_chains import Receipt


@dataclass(frozen=True)
class Chain:
    left: int
    right: int
    low: tuple[int, int] | None = None  # (vertex, size)
    high: tuple[int, int] | None = None


@dataclass(frozen=True)
class Schedule:
    pages: tuple[tuple[tuple[int, str, int], ...], ...]
    first: tuple[int, ...]
    matching: tuple[tuple[int, int], ...]
    cover: tuple[int, ...]
    lower: int
    limit: int


def _cover(edges):
    # A leaf can always give its place in a minimum cover to its neighbor.
    adj = {}
    for a, b in sorted(edges):
        adj.setdefault(a, set()).add(b)
        adj.setdefault(b, set()).add(a)
    leaves = deque(sorted(a for a in adj if len(adj[a]) == 1))
    cover, matching = set(), []

    def remove(v):
        for w in sorted(adj.pop(v)):
            adj[w].remove(v)
            if len(adj[w]) == 1:
                leaves.append(w)

    while leaves:
        a = leaves.popleft()
        if a in adj and adj[a]:
            b, = adj[a]
            matching.append((a, b))
            cover.add(b)
            remove(b)
    # Bound the residual cover by twice a matching, including on odd cycles.
    for a, b in sorted(edges):
        if a in adj and b in adj:
            matching.append((a, b))
            cover.update((a, b))
            remove(a)
            remove(b)
    return cover, tuple(matching)


def quote(chains, capacity, *, cover=None):
    """Return the physical map, first batch, lower certificate and hard limit."""
    if (type(capacity) is not int or capacity < 1
            or type(chains) is not tuple or not chains):
        raise ValueError("expected a nonempty tuple and positive capacity")
    outer, inner, private, edges = {}, {}, [], set()
    for h, c in enumerate(chains):
        if type(c) is not Chain or any(
                type(n) is not int or not 1 <= n <= capacity for n in (c.left, c.right)):
            raise ValueError("two positive middle lengths must fit")
        for end in (c.low, c.high):
            if end is None:
                continue
            if (type(end) is not tuple or len(end) != 2 or type(end[0]) is not int
                    or type(end[1]) is not int or not 1 <= end[1] <= capacity):
                raise ValueError("expected (vertex, positive length)")
        if c.low and c.high:
            if c.low[0] == c.high[0]:
                raise ValueError("endpoints must be distinct")
            edges.add(tuple(sorted((c.low[0], c.high[0]))))
        lo = c.low[1] if c.low else 0
        mid = lo + c.left
        hi = mid + c.right
        for end, start, side, partner in ((c.high, hi, "A", "B"), (c.low, 0, "B", "A")):
            if end:
                v, size = end
                if len(outer.setdefault(v, [])) + size > capacity:
                    raise ValueError("endpoints overflow a shared page")
                outer[v].extend((h, side, i) for i in range(start, start + size))
                inner.setdefault(v, []).extend((h, partner, i) for i in range(start, start + size))
        for s in "AB":
            for start, stop in ((lo, mid), (mid, hi)):
                private.append(tuple((h, s, i) for i in range(start, stop)))

    selected, matching = _cover(edges)
    if cover is not None:
        if (type(cover) is not tuple or any(type(v) is not int or v not in outer for v in cover)
                or len(set(cover)) != len(cover)):
            raise ValueError("expected distinct known vertices")
        selected = set(cover)
        if any(a not in selected and b not in selected for a, b in edges):
            raise ValueError("uncovered edge")
    vertices = sorted(outer)
    ends = [tuple(pool[v]) for pool in (outer, inner) for v in vertices]
    first = list(range(len(vertices)))
    for h, c in enumerate(chains):
        high = c.high is None or (c.low is not None and c.high[0] in selected)
        first.append(len(ends) + 4*h + (1 if high else 2))
    base = len(vertices) + 3*len(chains)
    return Schedule(tuple(ends + private), tuple(first), matching,
                    tuple(sorted(selected)), base + len(matching), base + len(selected))


def inspect(chains, capacity, fetch, *, budget, cover=None):
    plan = quote(chains, capacity, cover=cover)
    if type(budget) is not int or budget < plan.limit:
        raise ValueError("insufficient budget")
    page = {site: p for p, row in enumerate(plan.pages) for site in row}
    sizes = [c.left + c.right + sum(e[1] for e in (c.low, c.high) if e) for c in chains]
    last_a = [-1] * len(chains)
    first_b = sizes.copy()
    acquired, values = [], {}

    def buy(ids):
        if len(ids) + len(acquired) > plan.limit:
            raise RuntimeError("page limit exceeded")
        batch = tuple((p, plan.pages[p]) for p in ids)
        reply = fetch(batch)
        if (type(reply) is not dict or any(type(p) is not int for p in reply)
                or reply.keys() != set(ids)):
            raise ValueError("wrong page IDs")
        witness = None
        for p, sites in batch:
            row = reply[p]
            if (type(row) is not tuple or len(row) != len(sites)
                    or any(type(bit) is not bool for bit in row)):
                raise ValueError("one boolean per site required")
            acquired.append(p)
            for (h, s, i), bit in zip(sites, row):
                values[h, s, i] = bit
                if bit:
                    if s == "A":
                        last_a[h] = max(last_a[h], i)
                    else:
                        first_b[h] = min(first_b[h], i)
                    if last_a[h] >= first_b[h]:
                        witness = h, last_a[h], first_b[h]
        return witness

    witness = buy(plan.first)
    if witness is not None:
        return Receipt(tuple(acquired), 1, witness, None)
    needed = set()
    for h, (x, y, n) in enumerate(zip(last_a, first_b, sizes)):
        # The first batch saw a suffix of A and prefix of B. Only one
        # middle chunk belongs to neither, even with an absent endpoint.
        if x >= 0:
            needed.update(page[h, "B", i] for i in range(x+1))
        elif y < n:
            needed.update(page[h, "A", i] for i in range(y, n))
        else:
            needed.update(page[h, s, i] for i in range(n) for s in "AB"
                          if (h, "A", i) not in values and (h, "B", i) not in values)
    needed.difference_update(acquired)
    witness = buy(sorted(needed))
    if witness is not None:
        return Receipt(tuple(acquired), 2, witness, None)

    cuts = []
    for h, n in enumerate(sizes):
        cut = max((i+1 for i in range(n) if values.get((h, "A", i), True)), default=0)
        if any(values.get((h, "B", i), True) for i in range(cut)):
            raise RuntimeError("incomplete cut")
        cuts.append(cut)
    return Receipt(tuple(acquired), 2, None, tuple(cuts))
