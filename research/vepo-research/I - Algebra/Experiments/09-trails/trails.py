"""Count schedules modulo disjoint adjacent swaps using local transition trails."""
from collections import Counter, defaultdict, deque
from itertools import product
from math import prod


def trails(edges, start):
    """Yield every labeled Euler trail from start, ordered lexicographically."""
    remaining = set(edges)
    prefix = []

    def connected(at):
        # Degree balances follow from consuming a path from a balanced instance.
        # Also correct as a necessary pruning condition on arbitrary inputs.
        links = defaultdict(set)
        for j in remaining:
            x, y = edges[j]
            links[x].add(y)
            links[y].add(x)
        todo, seen = [at], {at}
        while todo:
            for vertex in links[todo.pop()]:
                if vertex not in seen:
                    seen.add(vertex)
                    todo.append(vertex)
        return len(seen) == len(links)

    def extend(at):
        if not remaining:
            yield tuple(prefix)
            return
        choices = sorted(j for j in remaining if edges[j][0] == at)
        for j in choices:
            remaining.remove(j)
            prefix.append(j)
            nxt = edges[j][1]
            if len(choices) == 1 or connected(nxt):
                yield from extend(nxt)
            prefix.pop()
            remaining.add(j)
    yield from extend(start)


def schedule(jobs, words):
    """A deterministic linear extension, or None when cyclic."""
    incoming = dict.fromkeys(sorted(jobs), 0)
    succ = defaultdict(list)
    for word in words:
        for a, b in zip(word, word[1:]):
            succ[a].append(b)
            incoming[b] += 1
    todo = deque(j for j in incoming if not incoming[j])
    result = []
    while todo:
        j = todo.popleft()
        result.append(j)
        for k in succ[j]:
            incoming[k] -= 1
            if not incoming[k]:
                todo.append(k)
    return tuple(result) if len(result) == len(incoming) else None


def peel(local):
    """Leave only the bipartite 2-core. Vertices in local are coordinates."""
    adjacent = defaultdict(set)
    for c, orders in local.items():
        for j in orders[0]:
            adjacent[0,c].add((1,j))
            adjacent[1,j].add((0,c))
    todo = deque(v for v, links in adjacent.items() if len(links) < 2)
    while todo:
        v = todo.popleft()
        for u in adjacent.pop(v):
            adjacent[u].remove(v)
            if len(adjacent[u]) == 1:
                todo.append(u)
    return adjacent


def factors(local):
    """Factor a nonempty family of complete local trail lists.

    Each factor is a counter of precedence words on retained job vertices.
    The empty word imposes no constraints. A word (j,j) forbids a self-cycle.
    """
    core = peel(local)
    free, choices = 1, []
    ends = {j for (kind, j), links in core.items() if kind == 1 and len(links) != 2}
    labels = {}
    touch = defaultdict(list)
    for c, orders in local.items():
        retained = {j for _, j in core.get((0,c), ())}
        if not retained:
            free *= len(orders)
            continue
        counts = Counter(tuple(j for j in word if j in retained) for word in orders)
        if len(retained) > 2:
            ends.update(retained)
            choices.append(counts)
        else:
            labels[c] = counts
            for j in retained:
                touch[j].append(c)

    # Walk all paths of degree-two coordinates. An isolated cycle has no
    # junctions, so introduce a single artificial endpoint for that cycle.
    seen = set()
    for start in sorted(ends) + sorted(touch.keys() - ends):
        for label in touch[start]:
            if label in seen:
                continue
            point = start
            forward = reverse = total = 1
            while True:
                assert label not in seen
                seen.add(label)
                counts = labels[label]
                a, b = next(iter(counts))
                nxt = b if point == a else a
                forward *= counts[point,nxt]
                reverse *= counts[nxt,point]
                total *= sum(counts.values())
                point = nxt
                if point in ends or point == start:
                    break
                left, right = touch[point]
                label = right if left == label else left
            options = Counter()
            options[start,point] += forward
            options[point,start] += reverse
            options[()] += total - forward - reverse
            choices.append(+options)
    assert len(seen) == len(labels)
    return free, choices


def count(local, limit=None):
    """Exact count over supplied trail lists. Refuse above a tuple budget."""
    if any(not words for words in local.values()):
        return 0, 0
    free, choices = factors(local)
    work = prod(map(len, choices))
    if limit is not None and work > limit:
        return None, work
    jobs = {j for table in choices for word in table for j in word}
    value = 0
    for words in product(*choices):
        if schedule(jobs, words) is not None:
            value += prod(table[w] for table, w in zip(choices, words))
    return free * value, work
