"""Untrusted scheduling hints for two immutable ancestry readers.

Names are integer IDs in tie order. Parent iterables are finite, complete
and stable. A failed proof returns None. Provider exceptions propagate.
"""

from collections import deque
from typing import NamedTuple


class Answer(NamedTuple):
    heads: tuple[int, ...]
    planner: int | None
    raw: int | None


def _query(tips, weights):
    if len(tips) != 2 or any(type(x) is not int for x in tips) or tips[0] == tips[1]:
        raise ValueError("expected two distinct integer tip IDs")
    if len(weights) != 2 or any(type(m) is not int or m <= 0 for m in weights):
        raise ValueError("expected two positive integer multiplicities")


def encode(tips, rows):
    """Encode a discoverable subset of rows, using their original parent order."""
    _query(tips, (1, 1))
    if not 0 < len(rows) < 1 << 14:
        raise ValueError("row count outside frame limits")
    flags = sum(1 << i for i, v in enumerate(tips) if v in rows)
    data = bytearray((len(rows) * 4 + flags).to_bytes(2, "little"))
    queue = [v for v in tips if v in rows]
    scheduled = set(queue)
    pos = 0
    for v in queue:
        for w in rows[v]:
            if w in scheduled:
                continue
            if pos % 8 == 0:
                data.append(0)
            if w in rows:
                data[-1] |= 1 << (pos % 8)
                scheduled.add(w)
                queue.append(w)
            pos += 1
    if len(rows) != len(queue):
        raise ValueError("unreachable rows")
    return bytes(data)


def receive(frame, tips, weights, read, *, budget):
    """Read at most budget distinct parent rows. Caller supplies the trusted query."""
    _query(tips, weights)
    if type(budget) is not int or budget < 0:
        raise ValueError("expected a nonnegative read budget")
    if type(frame) is not bytes or len(frame) < 2:
        return None
    header = int.from_bytes(frame[:2], "little")
    count = header >> 2
    queue = [v for i, v in enumerate(tips) if header & (1 << i)]
    if not 0 < len(queue) <= count <= budget:
        return None
    # Each scheduled row contributes exactly one flag or incident bit.
    if len(queue) + sum(b.bit_count() for b in memoryview(frame)[2:]) != count:
        return None
    scheduled = set(queue)
    skipped = set(tips) - scheduled
    rows = {}
    pos = 16
    for v in queue:
        rows[v] = tuple(read(v))
        for w in rows[v]:
            if type(w) is not int:
                raise ValueError("noninteger parent ID")
            if w in scheduled:
                continue
            if pos >= len(frame) * 8:
                return None
            if frame[pos // 8] & (1 << (pos % 8)):
                if w in skipped or len(queue) == count:
                    return None
                queue.append(w)
                scheduled.add(w)
            else:
                skipped.add(w)
            pos += 1
    if len(rows) != count or (pos + 7) // 8 != len(frame):
        return None
    if pos % 8 and frame[-1] >> (pos % 8):
        return None
    return certify(rows, tips, weights)


def _dist(graph, root):
    d = {root: 0}
    queue = deque([root])
    while queue:
        v = queue.popleft()
        for w in graph.get(v, ()):
            if w not in d:
                d[w] = d[v] + 1
                queue.append(w)
    return d


def _optimistic(d, order, rows, pending):
    # Bits identify reachable unopened rows in order of distance from this tip.
    frontier = sorted((p for p in pending if p in d), key=d.get)
    full = (1 << len(frontier)) - 1
    masks = {p: 1 << j for j, p in enumerate(frontier)}
    best = dict(d)
    for x in order:
        mask = masks.get(x, 0)
        for y in rows.get(x, ()):
            mask |= masks[y]
        masks[x] = mask
        eligible = full ^ mask
        if eligible:
            j = (eligible & -eligible).bit_length() - 1
            cost = d[frontier[j]] + 1
            best[x] = min(best.get(x, cost), cost)
    if frontier:
        best[None] = 1 + d[frontier[0]]  # A fresh, earliest rival.
    return best


def certify(rows, tips, weights):
    """Return the common Answer of all acyclic completions, or None.

    Input rows map integer IDs to reusable sequences of parent IDs. Missing
    rows are unknown. Fresh names may occupy arbitrary positions in tie order.
    """
    _query(tips, weights)
    children = {v: [] for v in tips}
    for v, parents in rows.items():
        children.setdefault(v, [])
        for p in parents:
            children.setdefault(p, []).append(v)
    remaining = {v: len(rows.get(v, ())) for v in children}
    order = [v for v in children if not remaining[v]]
    for v in order:
        for child in children[v]:
            remaining[child] -= 1
            if not remaining[child]:
                order.append(child)
    if len(order) != len(children):
        raise ValueError("cycle in provider rows")

    a, b = tips
    da, db = _dist(rows, a), _dist(rows, b)
    pending = children.keys() - rows.keys()
    heads = (a,) if b in da else (b,) if a in db else (a, b)
    if len(heads) == 2 and any((p in da) != (p in db) for p in pending):
        return None
    common = da.keys() & db.keys()
    la = _optimistic(da, order, rows, pending)
    lb = _optimistic(db, order, rows, pending)
    rivals = la.keys() & lb.keys()
    if not common:
        return None if rivals else Answer(heads, None, None)

    def winner(ma, mb):
        w = min(common, key=lambda v: (ma * da[v] + mb * db[v], v))
        suffix = _dist(children, w)
        for x in rivals:
            # An improvement to x may inevitably improve w in the same graph.
            ua, ub = da[w], db[w]
            if x in suffix:
                ua = min(ua, la[x] + suffix[x])
                ub = min(ub, lb[x] + suffix[x])
            gap = ma * (la[x] - ua) + mb * (lb[x] - ub)
            if gap < 0 or (gap == 0 and (x is None or x < w)):
                return None
        return w

    raw = winner(*weights)
    if raw is None:
        return None
    planner = None
    if len(heads) == 2:
        planner = raw if weights[0] == weights[1] else winner(1, 1)
        if planner is None:
            return None
    return Answer(heads, planner, raw)
