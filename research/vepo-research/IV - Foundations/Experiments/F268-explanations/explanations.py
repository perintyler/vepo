"""Two rounds of short checkpoint failure explanations. See EXPLANATIONS.md."""

from dataclasses import dataclass

from reordering import Route, Schedule


@dataclass(frozen=True)
class Recovery:
    word: tuple[str, ...]
    sizes: tuple[int, ...]
    passed: tuple[tuple[str, ...], ...]
    route: Route


def _prefixes(labels, edges):
    """All proper nonempty prefixes in alternating layouts of span one or three."""
    n = len(labels)
    rank = {x: i for i, x in enumerate(labels)}
    parents = {x: set() for x in labels}
    children = {x: set() for x in labels}
    for x, y in edges:
        parents[y].add(x)
        children[x].add(y)
    for graph in (parents, children):
        if (sum(not s for s in graph.values()) != 1
                or any(len(s) > 2 for s in graph.values())):
            raise ValueError("invalid explanation degrees or endpoints")
    source = next(x for x in labels if not parents[x])
    # Store a representative prefix set per last triple. All older vertices
    # must already have a successor, so they are ancestors of this triple.
    layers = [{(): frozenset()}]
    links = []
    for k in range(n):
        nxt, incoming = {}, {}
        for tail, seen in layers[-1].items():
            options = {source} if not tail else set().union(*(children[x] for x in tail))
            for x in sorted(options - seen, key=rank.get):
                if (rank[x] >= n // 2) != bool(k % 2) or not parents[x].issubset(tail):
                    continue
                if any(len(tail) - tail.index(p) not in (1, 3) for p in parents[x]):
                    continue
                after = seen | {x}
                if len(tail) == 3 and not children[tail[0]] <= after:
                    continue
                key = tail[-2:] + (x,)
                if key in nxt and nxt[key] != after:
                    raise ValueError("incompatible prefix histories")
                nxt[key] = after
                incoming.setdefault(key, set()).add(tail)
        if not nxt or len(nxt) > 125:
            raise ValueError("no compatible bounded-span layout")
        layers.append(nxt)
        links.append(incoming)
    live = set(layers[-1])
    result = set()
    for k in range(n - 1, 0, -1):
        live = set().union(*(links[k][key] for key in live))
        result.update(layers[k][key] for key in live)
    return result


def _route(start, target, gate, word):
    steps = []
    current = list(start)

    def swap(i):
        steps.append(i)
        current[i], current[i + 1] = current[i + 1], current[i]

    for x in word:
        j, t = current.index(x), current.index(gate)
        for i in range(j, t) if j < t else range(j - 1, t - 1, -1):
            swap(i)
    for i, x in enumerate(target):
        for j in range(current.index(x) - 1, i - 1, -1):
            swap(j)
    return Route(True, tuple(steps))


def verify(gate, passed, route):
    """Sufficient evidence check using only passing orders. Endpoints come first."""
    if (type(passed) is not tuple or len(passed) < 2 or type(route) is not Route
            or route.connected is not True or type(route.swaps) is not tuple):
        raise ValueError("expected passing endpoints and a connected route")
    start, target = passed[:2]
    model = Schedule(start, (gate,))
    positions, cuts = [], set()
    for order in passed:
        model.verify(order, order, Route(True, ()))
        positions.append({x: i for i, x in enumerate(order)})
        cuts.add(frozenset(order[:order.index(gate)]))
    w = list(start)
    for i in route.swaps:
        if type(i) is not int or not 0 <= i < len(w) - 1:
            raise ValueError("invalid adjacent swap")
        x, y = w[i:i + 2]
        w[i], w[i + 1] = y, x
        t = w.index(gate)
        if gate in (x, y):
            if frozenset(w[:t]) not in cuts:
                return False
        elif i < t:
            if not any(p[y] < min(p[x], p[gate]) for p in positions):
                return False
        elif not any(p[x] > max(p[y], p[gate]) for p in positions):
            return False
    return tuple(w) == target


def recover(a, b, gate, check, *, budget=6000, width=6000):
    """Recover alternating flips. Each reply is None or a violated (earlier, later)."""
    if (type(a) is not tuple or type(b) is not tuple or not a or len(a) != len(b)
            or not callable(check) or any(type(v) is not int or not 0 <= v <= 6000
                                         for v in (budget, width))):
        raise ValueError("invalid action groups, checker or limits")
    labels = a + b
    Schedule(labels + (gate,), (gate,))
    n = len(labels)
    rank = dict(zip(labels, range(n)))
    all_labels = frozenset(labels)
    start, target = a + (gate,) + b, b + (gate,) + a
    answers, passed, sizes = {}, [start, target], []

    def ask(sets):
        fresh = sets.difference(answers)
        if not fresh:
            return
        if len(fresh) > width or sum(sizes) + len(fresh) > budget:
            raise ValueError("batch exceeds remaining limits")
        sizes.append(len(fresh))
        keys = sorted(fresh, key=lambda s: (len(s), sorted(rank[x] for x in s)))
        orders = []
        for s in keys:
            before = s.symmetric_difference(a)
            orders.append(tuple(x for x in labels if x in before) + (gate,)
                          + tuple(x for x in labels if x not in before))
        replies = check(tuple(orders))
        if type(replies) is not tuple or len(replies) != len(keys):
            raise ValueError("expected one reply per schedule in a tuple")
        for s, w, edge in zip(keys, orders, replies):
            if edge is None:
                passed.append(w)
            elif (type(edge) is not tuple or len(edge) != 2
                  or any(type(x) is not str or x not in rank for x in edge)
                  or edge[0] in s or edge[1] not in s):
                raise ValueError("expected a violated earlier-later pair")
            answers[s] = edge

    ask({frozenset([x]) for x in labels} | {all_labels - {x} for x in labels})
    ask(_prefixes(labels, {edge for edge in answers.values() if edge is not None}))
    hits = sorted((s for s, edge in answers.items() if edge is None), key=len)
    chain = [frozenset(), *hits, all_labels]
    if len(hits) != n - 1 or any(not x < y for x, y in zip(chain, chain[1:])):
        raise ValueError("expected a complete nested chain of passing sets")
    word = tuple(next(iter(y - x)) for x, y in zip(chain, chain[1:]))
    pos = {x: i for i, x in enumerate(word)}
    if (any((x in b) != bool(i % 2) for i, x in enumerate(word))
            or any(pos[y] - pos[x] not in (1, 3)
                   for x, y in (e for e in answers.values() if e is not None))):
        raise ValueError("replies contradict the alternating order or distance bound")
    route = _route(start, target, gate, word)
    if not verify(gate, tuple(passed), route):
        raise AssertionError("positive histories did not certify the route")
    return Recovery(word, tuple(sizes), tuple(passed), route)
