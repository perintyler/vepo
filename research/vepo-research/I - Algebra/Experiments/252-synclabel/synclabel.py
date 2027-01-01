"""Synthesize static synchronization labels across alternate histories."""
from progress import _bits
from routecover import covers


def forbidden(parents, masks, *, limit=2000000, tests=8000000):
    """Pairs incomparable on at least one complete history containing them."""
    sink = len(parents)-1
    out = {i: [] for i in range(-1, sink+1)}
    live = {-1}
    for j, row in enumerate(parents):
        for i in row:
            if not -1 <= i < j or masks[i, j] < 0:
                raise ValueError("invalid job")
            if i in live:
                out[i].append(j)
                live.add(j)
    future = {sink: 0}
    for i in reversed(range(-1, sink)):
        out[i] = [j for j in out[i] if j in future]
        for j in out[i]:
            future[i] = future.get(i, 0) | masks[i, j] | future[j]
    bad = set()
    moves = tests_used = peak = 0
    for a, row in out.items():
        for b in row:
            pending = {b: [masks[a, b] & future[b]]}
            for i in range(b, sink):
                for seen in pending.pop(i, ()):
                    for j in out[i]:
                        moves += 1
                        if moves > limit:
                            raise OverflowError("moves")
                        n = masks[i, j]
                        if not n & seen:
                            bad.add(((a, b), (i, j)))
                        new = (seen | n if n & seen else seen) & future[j]
                        group = pending.setdefault(j, [])
                        tests_used += 2*len(group)
                        if tests_used > tests:
                            raise OverflowError("tests")
                        if any(not t & ~new for t in group):
                            continue
                        group[:] = [t for t in group if t & ~new]
                        group.append(new)
                        peak = max(peak, len(group))
    return bad, (moves, tests_used, peak)


def graph(pairs, bad):
    incident = {}
    for i, pair in enumerate(pairs):
        for job in pair:
            incident[job] = incident.get(job, 0) | 1 << i
    enemies = dict.fromkeys(incident, 0)
    for a, b in bad:
        if a in incident and b in incident:
            enemies[a] |= incident[b]
            enemies[b] |= incident[a]
    return [enemies[a] | enemies[b] for a, b in pairs]


def color(adj):
    """Return a clique lower bound witness and a saturation-degree coloring."""
    todo = (1 << len(adj))-1
    clique = []
    left = todo
    while left:
        v = max(_bits(left), key=lambda i: (adj[i] & left).bit_count())
        clique.append(v)
        left &= adj[v]
    seen = [0]*len(adj)
    colors = [0]*len(adj)
    while todo:
        v = max(_bits(todo), key=lambda i: (seen[i].bit_count(), adj[i].bit_count()))
        c = (seen[v]+1) & ~seen[v]
        colors[v] = c
        todo ^= 1 << v
        for i in _bits(todo & adj[v]):
            seen[i] |= c
    return clique, colors


def synthesize(parents, masks):
    req, first = covers(parents, masks)
    bad, second = forbidden(parents, masks)
    pairs = sorted(req)
    adj = graph(pairs, bad)
    clique, colors = color(adj)
    labels = dict.fromkeys(masks, 0)
    for (a, b), c in zip(pairs, colors):
        labels[a] |= c
        labels[b] |= c
    if any(labels[a] & labels[b] for a, b in bad):
        raise AssertionError("incompatible labels")
    if any(not labels[a] & labels[b] for a, b in pairs):
        raise AssertionError("missing cover")
    return labels, [pairs[i] for i in clique], (first, second, len(bad),
            len(pairs), sum(x.bit_count() for x in adj)//2, len(set(colors)))


def seek(adj, colors, *, limit=100000):
    """Look for a clique matching a given proper coloring, capped search."""
    groups = {}
    for i, c in enumerate(colors):
        groups[c] = groups.get(c, 0) | 1 << i
    steps = 0

    def find(rows):
        nonlocal steps
        if not rows:
            return []
        steps += 1
        if steps > limit:
            raise OverflowError("clique nodes")
        first = min(rows, key=int.bit_count)
        rest = [x for x in rows if x != first]
        for i in _bits(first):
            nxt = [x & adj[i] for x in rest]
            if all(nxt):
                answer = find(nxt)
                if answer is not None:
                    return [i]+answer
        return None

    return find(list(groups.values())), steps
