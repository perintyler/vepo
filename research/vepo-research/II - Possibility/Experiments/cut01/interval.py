"""Exact bounded literal search on binary alternatives in physical file order.

Each option is bytes or None (opaque barrier). Reject a definite hit, abstain on
remaining incomplete evidence. The table limits are for research workloads.
"""
from bisect import bisect_left
from collections import Counter
from dataclasses import dataclass


@dataclass
class Diagram:
    order: tuple
    layers: list
    root: int
    work: dict

    def verdict(self, mask):
        state = self.root
        for bit, layer in zip(self.order, self.layers):
            state = layer[state][mask >> bit & 1]
        return 'PUF'[state]

    def support(self):
        return sorted(bit for bit, layer in zip(self.order, self.layers)
                      if any(a != b for a, b in layer))

    def counts(self):
        counts = Counter({self.root: 1})
        for layer in self.layers:
            updated = Counter()
            for src, count in counts.items():
                for dst in layer[src]:
                    updated[dst] += count
            counts = updated
        return {v: counts[i] for i, v in enumerate('PUF')}

    def optimize(self, scores, budget):
        """One nonnegative integer cost and signed gain per selected bit."""
        if len(scores) != len(self.order) or type(budget) is not int or budget < 0:
            raise ValueError('invalid budget or scores')
        if any(type(c) is not int or c < 0 or type(g) is not int for c, g in scores):
            raise ValueError('invalid cost or gain')
        labels = {self.root: {0: (0, 0)}}
        peak = retained = 1
        visits = 0
        for i, (bit, layer) in enumerate(zip(self.order, self.layers)):
            price, reward = scores[bit]
            new = {}
            entries = 0
            for src, points in labels.items():
                for take, dst in enumerate(layer[src]):
                    if i == len(self.order)-1 and dst != 0:
                        continue
                    pool = new.setdefault(dst, {})
                    for cost, (gain, neg_mask) in points.items():
                        visits += 1
                        c = cost + take * price
                        if c > budget:
                            continue
                        pair = gain + take * reward, neg_mask - (take << bit)
                        if c not in pool:
                            entries += 1
                            if entries > 100000:
                                raise OverflowError('label cap')
                        if c not in pool or pair > pool[c]:
                            pool[c] = pair
            peak = max(peak, entries)
            labels = {}
            for dst, pool in new.items():
                best = None
                keep = {}
                for cost, pair in sorted(pool.items()):
                    if best is None or pair[0] > best:
                        keep[cost] = pair
                        best = pair[0]
                if keep:
                    labels[dst] = keep
                    retained += len(keep)
        return ([(c, g, -x) for c, (g, x) in labels.get(0, {}).items()],
                dict(peak_candidates=peak, retained=retained, visits=visits))


def compile_literal(pattern, options, order=None):
    n = len(options)
    order = tuple(range(n) if order is None else order)
    if not isinstance(pattern, bytes) or not pattern or sorted(order) != list(range(n)):
        raise ValueError('expected nonempty bytes and a permutation')
    if any(len(pair) != 2 or any(w is not None and not isinstance(w, bytes)
                                for w in pair) for pair in options):
        raise ValueError('expected pairs of byte strings or holes')
    m = len(pattern)
    # KMP transitions on the observed alphabet, with an absorbing hit.
    alphabet = {b for pair in options for w in pair if w for b in w}
    fail = [0] * m
    for i in range(1, m):
        q = fail[i-1]
        while q and pattern[i] != pattern[q]:
            q = fail[q-1]
        fail[i] = q + (pattern[i] == pattern[q])
    table = []
    for q in range(m):
        table.append({b: q+1 if pattern[q] == b else
                      table[fail[q-1]][b] if q else 0 for b in alphabet})
    table.append(dict.fromkeys(alphabet, m))
    work = Counter(cells=len(table)*len(alphabet), runs=0, peak=1,
                   transitions=0, joins=0, edges=0, bytes=0)

    def action(word):
        if word is None:
            return (0,)*m + (m,)
        work['bytes'] += len(word)
        work['transitions'] += len(word)*(m+1)
        out = list(range(m+1))
        for b in word:
            out = [table[q][b] for q in out]
        return tuple(out)

    def compose(left, right):
        work['joins'] += 1
        return tuple(right[q] for q in left)

    # Each key holds uncertainty and a map per maximal assigned interval.
    # A hit anywhere within an interval is independent of surrounding words.
    hit = (False, None)
    start = []
    placed = set()
    states = {(False, ()): 0}
    layers = []
    for bit in order:
        rank = bisect_left(start, bit)
        left, right = bit-1 in placed, bit+1 in placed
        lo, hi = rank-int(left), rank+int(right)
        start[lo:hi] = [start[lo] if left else bit]
        placed.add(bit)
        work['runs'] = max(work['runs'], len(start))
        actions = tuple(map(action, options[bit]))
        targets, row = {}, []
        if work['edges'] + 2*len(states) > 100000:
            raise OverflowError('edge cap')
        for unknown, maps in states:
            children = []
            for take, a in enumerate(actions):
                key = hit
                if maps is not None:
                    if left:
                        a = compose(maps[lo], a)
                    if right:
                        a = compose(a, maps[rank])
                    if a[0] != m:
                        if start[lo] == 0:
                            a = (a[0],)*m + (m,)
                        key = (unknown or options[bit][take] is None,
                               maps[:lo] + (a,) + maps[hi:])
                children.append(targets.setdefault(key, len(targets)))
                if len(targets) > 10000:
                    raise OverflowError('width cap')
            row.append(tuple(children))
        work['edges'] += 2*len(row)
        work['peak'] = max(work['peak'], len(targets))
        layers.append(row)
        states = targets

    # Quotient by suffix verdict function, retaining levels for score updates.
    ids = [2 if maps is None else int(u) for u, maps in states]
    for i in reversed(range(n)):
        unique = {}
        ids = [unique.setdefault((ids[a], ids[b]), len(unique))
               for a, b in layers[i]]
        layers[i] = list(unique)
    work['quotient_edges'] = 2*sum(map(len, layers))
    work['quotient_peak'] = max(map(len, layers), default=0)
    return Diagram(order, layers, ids[0], dict(work))
