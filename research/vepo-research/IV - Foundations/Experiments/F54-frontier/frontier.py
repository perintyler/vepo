"""Exact ordered trace discovery on byte menus. See FRONTIER.md."""
from collections import defaultdict
from dataclasses import dataclass

from safe_pair import Probe


@dataclass(frozen=True)
class Trace:
    # (position, 256-bit membership mask, decision), in observation order.
    tests: tuple[tuple[int, int, bool], ...]
    label: object


@dataclass(frozen=True)
class Receipt:
    probe: Probe
    trace: Trace


_ANY = (1 << 256) - 1


class _Graph:
    """Topological vertex order, one byte or epsilon per arc."""

    def __init__(self):
        self.out = []
        self.pos = []
        self.ends = set()
        self.node(0)

    def node(self, pos):
        self.pos.append(pos)
        self.out.append([])
        return len(self.out) - 1

    def counts(self, masks):
        ways = [0] * len(self.out)
        for v in reversed(range(len(ways))):
            ways[v] = int(v in self.ends) + sum(
                ways[w] for w, b, _ in self.out[v]
                if b is None or masks[self.pos[v]] >> b & 1)
        return ways

    def select(self, masks, ways, rank):
        if type(rank) is not int or not 0 <= rank < ways[0]:
            raise ValueError("invalid sample rank")
        v = 0
        choices = []
        text = bytearray()
        while v not in self.ends:
            for w, b, j in self.out[v]:
                if b is not None and not (masks[self.pos[v]] >> b & 1):
                    continue
                if rank >= ways[w]:
                    rank -= ways[w]
                    continue
                if j is not None:
                    choices.append(j)
                if b is not None:
                    text.append(b)
                v = w
                break
            else:
                raise ValueError("inconsistent path weights")
        return Probe(tuple(choices), bytes(text))

    def siblings(self, tests, start):
        # Earliest discrepancy per position and byte, then per complete path.
        q = len(tests)
        scores = {}
        for r in reversed(range(q)):
            i, mask, result = tests[r]
            if i not in scores:
                scores[i] = [q] * 256
            for b in range(256):
                if bool(mask >> b & 1) != result:
                    scores[i][b] = r
        arcs = [[(w, scores[p][b] if b is not None and p in scores else q)
                 for w, b, _ in edges] for p, edges in zip(self.pos, self.out)]
        tail = [-1] * len(arcs)
        for v in reversed(range(len(arcs))):
            tail[v] = max((min(r, tail[w]) for w, r in arcs[v]),
                          default=q if v in self.ends else -1)
        head = [-1] * len(arcs)
        head[0] = q
        found = set()
        for v, edges in enumerate(arcs):
            for w, r in edges:
                head[w] = max(head[w], min(head[v], r))
                if start <= r < q and head[v] >= r and tail[w] >= r:
                    found.add(r)
        return sorted(found)


def _histories(sites, length):
    g = _Graph()
    layer = {0: 0}
    for menu in sites:
        ends = defaultdict(list)
        for p, root in layer.items():
            for j, word in enumerate(menu):
                if p + len(word) > length:
                    continue
                v = root
                for offset, b in enumerate(word[:-1]):
                    w = g.node(p + offset + 1)
                    g.out[v].append((w, b, None))
                    v = w
                ends[p + len(word)].append((v, word[-1] if word else None, j))
        layer = {}
        for p, arrivals in ends.items():
            w = layer[p] = g.node(p)
            for v, b, j in arrivals:
                g.out[v].append((w, b, j))
    if length in layer:
        g.ends.add(layer[length])
    return g


def _texts(g, limit):
    def close(nodes):
        stack = list(nodes)
        while stack:
            v = stack.pop()
            for w, b, _ in g.out[v]:
                if b is None and w not in nodes:
                    nodes.add(w)
                    stack.append(w)
        return frozenset(nodes)

    d = _Graph()
    states = [close({0})]
    ids = {states[0]: 0}
    for v, state in enumerate(states):
        if state & g.ends:
            d.ends.add(v)
            continue
        groups = defaultdict(set)
        for u in sorted(state):
            for w, b, _ in g.out[u]:
                if b is not None:
                    groups[b].add(w)
        for b, group in sorted(groups.items()):
            target = close(group)
            if target not in ids:
                if len(states) >= limit:
                    raise OverflowError("distinct-text state limit exceeded")
                ids[target] = d.node(d.pos[v] + 1)
                states.append(target)
            d.out[v].append((ids[target], b, None))
    return d


def _check(probe, trace, prefix):
    if not isinstance(trace, Trace) or not isinstance(trace.tests, tuple):
        raise ValueError("expected a complete ordered trace")
    for test in trace.tests:
        if not isinstance(test, tuple) or len(test) != 3:
            raise ValueError("malformed test")
        i, mask, result = test
        if (type(i) is not int or not 0 <= i < len(probe.text)
                or type(mask) is not int or not 0 <= mask <= _ANY
                or type(result) is not bool or bool(mask >> probe.text[i] & 1) != result):
            raise ValueError("test does not match input")
    if trace.tests[:len(prefix)] != prefix:
        raise ValueError("inconsistent observer prefix")


def waves(sites, length, observe, randrange, *, text_limit=None):
    """Yield tuples of receipts. Supply a positive text_limit for uniform texts."""
    sites = tuple(tuple(menu) for menu in sites)
    if (type(length) is not int or length < 0
            or any(not menu or any(not isinstance(w, bytes) for w in menu)
                   for menu in sites)):
        raise ValueError("expected byte menus and nonnegative length")
    if text_limit is not None and (type(text_limit) is not int or text_limit < 1):
        raise ValueError("expected a positive distinct-text state limit")
    if length > sum(max(map(len, menu)) for menu in sites):
        return
    histories = _histories(sites, length)
    if not histories.ends:
        return
    g = histories if text_limit is None else _texts(histories, text_limit)
    pending = [()]
    while pending:
        probes = []
        for prefix in pending:
            masks = [_ANY] * length
            for i, mask, result in prefix:
                masks[i] &= mask if result else _ANY ^ mask
            counts = g.counts(masks)
            p = g.select(masks, counts, randrange(counts[0]))
            if g is not histories:
                exact = [1 << b for b in p.text]
                p = histories.select(exact, histories.counts(exact), 0)
            probes.append(p)
        replies = tuple(observe(tuple(probes)))
        if len(replies) != len(probes):
            raise ValueError("expected one reply per probe")
        next_wave = []
        for p, trace, prefix in zip(probes, replies, pending):
            _check(p, trace, prefix)
            for r in g.siblings(trace.tests, len(prefix)):
                i, mask, result = trace.tests[r]
                next_wave.append(trace.tests[:r] + ((i, mask, not result),))
        yield tuple(Receipt(p, t) for p, t in zip(probes, replies))
        pending = next_wave
