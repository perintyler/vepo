"""Collapse duplicate strings locally before exploring ordered traces. See SEGMENTS.md."""
from math import prod

from frontier import Receipt, _ANY, _Graph, _check, _histories, _texts


def _sums(sites, limit):
    rows = [{0}]
    for menu in sites:
        lens = set(map(len, menu))
        rows.append({a + b for a in rows[-1] for b in lens if a + b <= limit})
    return rows


def _local(sites, length, limit):
    g = _histories(sites, length)
    live = set(g.ends)
    for v in reversed(range(len(g.out))):
        g.out[v] = [arc for arc in g.out[v] if arc[0] in live]
        if g.out[v]:
            live.add(v)
    return _texts(g, limit)


def _options(sites, offsets, a, b, length):
    sizes = _sums(sites[a:b], length)[-1]
    return [(i, j) for i in sorted(offsets[a]) for j in sorted(offsets[b])
            if j - i in sizes]


def _choose(sites, offsets, length, limit):
    # best[b] includes the width of b (one for the final boundary).
    best = {0: (1, 0, ())}
    for b in range(1, len(sites) + 1):
        for a in range(b):
            if a not in best:
                continue
            bound, count, path = best[a]
            candidate = (bound * len(offsets[b]), count + 1, path + (b,))
            if b in best and best[b] <= candidate:
                continue
            pairs = _options(sites, offsets, a, b, length)
            try:
                for size in sorted({j - i for i, j in pairs}):
                    _local(sites[a:b], size, limit)
            except OverflowError:
                continue
            best[b] = candidate
    if len(sites) not in best:
        raise OverflowError("no partition fits the local state limit")
    return best[len(sites)][2][:-1]


def _join(sites, offsets, boundaries, length, limit):
    result = _Graph()
    layer = {0: 0}
    paths = {0: 1}
    for a, b in zip(boundaries, boundaries[1:]):
        parts = {}
        ends = {}
        counts = {}
        for i, j in _options(sites, offsets, a, b, length):
            counts[j] = counts.get(j, 0) + paths[i]
            if j - i not in parts:
                parts[j - i] = _local(sites[a:b], j - i, limit)
            g = parts[j - i]
            nodes = [result.node(i + pos) for pos in g.pos]
            result.out[layer[i]].append((nodes[0], None, None))
            for u, arcs in enumerate(g.out):
                result.out[nodes[u]] = [(nodes[v], ch, None) for v, ch, _ in arcs]
            ends.setdefault(j, []).extend(nodes[v] for v in sorted(g.ends))
        layer = {}
        paths = counts
        for j, previous in sorted(ends.items()):
            layer[j] = result.node(j)
            for u in previous:
                result.out[u].append((layer[j], None, None))
    result.ends.add(layer[length])
    return result, paths[length]


class Segments:
    """Compile one menu language. Cuts count sites before each internal boundary."""

    def __init__(self, sites, length, limit, *, cuts=None):
        sites = tuple(tuple(menu) for menu in sites)
        if (type(length) is not int or length < 0
                or type(limit) is not int or limit < 1
                or any(not menu or any(not isinstance(w, bytes) for w in menu)
                       for menu in sites)):
            raise ValueError("expected byte menus, nonnegative length, positive limit")
        if cuts is not None:
            cuts = tuple(cuts)
            if (any(type(c) is not int or not 0 < c < len(sites) for c in cuts)
                    or tuple(sorted(set(cuts))) != cuts):
                raise ValueError("cuts must be increasing interior site counts")
        self.length = length
        self.cuts = cuts or ()
        self.paths = self.offset_paths = self.width_product = 0
        prefix = _sums(sites, length)
        if length not in prefix[-1]:
            return
        suffix = _sums(reversed(sites), length)[::-1]
        offsets = [{i for i in left if length - i in right}
                   for left, right in zip(prefix, suffix)]
        if cuts is None:
            self.cuts = _choose(sites, offsets, length, limit)
        edges = (0,) + self.cuts + (len(sites),)
        self.width_product = prod(len(offsets[c]) for c in self.cuts)
        self._graph, self.offset_paths = _join(sites, offsets, edges, length, limit)
        self.paths = self._graph.counts([_ANY] * length)[0]
        self._source = _histories(sites, length)

    def multiplicity(self, text):
        """Number of distinct block tuples yielding this text."""
        if not isinstance(text, bytes):
            raise ValueError("expected bytes")
        if not self.paths or len(text) != self.length:
            return 0
        return self._graph.counts([1 << b for b in text])[0]

    def _sample(self, prefix, randrange):
        masks = [_ANY] * self.length
        for i, mask, result in prefix:
            masks[i] &= mask if result else _ANY ^ mask
        ways = self._graph.counts(masks)
        p = self._graph.select(masks, ways, randrange(ways[0]))
        exact = [1 << b for b in p.text]
        return self._source.select(exact, self._source.counts(exact), 0)

    def waves(self, observe, randrange):
        """Use the FRONTIER.md protocol with uniform block-tuple ranks."""
        pending = [()] if self.paths else []
        while pending:
            probes = tuple(self._sample(prefix, randrange) for prefix in pending)
            replies = tuple(observe(probes))
            if len(replies) != len(probes):
                raise ValueError("expected one reply per probe")
            following = []
            for p, trace, prefix in zip(probes, replies, pending):
                _check(p, trace, prefix)
                for r in self._graph.siblings(trace.tests, len(prefix)):
                    i, mask, result = trace.tests[r]
                    following.append(trace.tests[:r] + ((i, mask, not result),))
            yield tuple(Receipt(p, t) for p, t in zip(probes, replies))
            pending = following
