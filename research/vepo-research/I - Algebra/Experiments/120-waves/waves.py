"""Eliminate temporary line appearances and bound worst-case output by phases."""

from collections import Counter, defaultdict
from dataclasses import dataclass


@dataclass(frozen=True)
class Batch:
    order: tuple
    required: tuple
    layers: tuple
    minimum: int

    def covers(self):
        """Transitive reduction. Uses a bitset of descendants per changed job."""
        pos = {v: i for i, v in enumerate(self.order)}
        later = defaultdict(list)
        for a, b, _ in self.required:
            later[a].append(b)
        out = []
        desc = {}
        for a in reversed(self.order):
            bits = 0
            for b in sorted(later[a], key=pos.__getitem__):
                flag = 1 << pos[b]
                if not bits & flag:
                    out.append((a, b))
                    bits |= desc[b] | flag
            desc[a] = bits
        return tuple(reversed(out))

    def worst(self, waves):
        """Worst toggles over arbitrary permutations inside each phase."""
        phase = {}
        for j, row in enumerate(waves):
            for a in row:
                if a in phase:
                    raise ValueError("repeated flip")
                phase[a] = j
        if phase.keys() != set(self.order):
            raise ValueError("incomplete switch set")
        return self.minimum + 2*sum(w for a, b, w in self.required if phase[a] >= phase[b])

    def bounded(self, count, *, width_limit=14, work=None):
        """Exact minimum worst-case output in at most count phases."""
        if type(count) is not int or count < 1:
            raise ValueError("expected positive phase budget")
        if len(self.layers) <= count:
            return self.layers
        if count == 1:
            return (self.order,)
        incoming, last = defaultdict(list), {}
        for a, b, w in self.required:
            incoming[b].append((a, w))
        for b in self.order:
            for a, w in incoming[b]:
                last[a] = b
        states = {(): (0, 0)}
        live = []
        for v in self.order:
            layout = {a: i for i, a in enumerate(live)}
            retain = [i for i, a in enumerate(live) if last[a] != v]
            if v in last:
                retain.append(len(live))
            if width_limit is not None and len(retain) > width_limit:
                raise OverflowError("phase frontier limit")
            if work is not None:
                work['peak'] = max(work.get('peak', 0), len(retain))
                work['choices'] = work.get('choices', 0) + count * len(states)
            nxt = {}
            for labels, (cost, code) in states.items():
                for label in range(count):
                    extra = sum(w for a, w in incoming[v] if labels[layout[a]] >= label)
                    full = labels + (label,)
                    key = tuple(full[i] for i in retain)
                    candidate = cost+extra, count*code+label
                    if key not in nxt or candidate < nxt[key]:
                        nxt[key] = candidate
            states = nxt
            live.append(v)
            live = [live[i] for i in retain]
        _, code = states[()]
        result = [[] for _ in range(count)]
        for v in reversed(self.order):
            code, phase = divmod(code, count)
            result[phase].append(v)
        return tuple(tuple(reversed(row)) for row in result if row)


def schedule(history, start, target):
    """Each changed job flips exactly once. Inputs are sets of active jobs."""
    start = history._mask(start)
    target = history._mask(target)
    down = start - target
    up = target - start
    order = tuple(sorted(down) + sorted(up, reverse=True))
    edges = Counter()
    minimum = 0
    for b, d in history.atoms:
        old = (b is None or b in start) and d not in start
        new = (b is None or b in target) and d not in target
        minimum += old != new
        if b in down and d in down:
            edges[b, d] += 1
        elif b in up and d in up:
            edges[d, b] += 1
    incoming = defaultdict(list)
    for a, b in edges:
        incoming[b].append(a)
    layers, level = [], {}
    for v in order:
        k = 1 + max((level[u] for u in incoming[v]), default=-1)
        level[v] = k
        if k == len(layers):
            layers.append([])
        layers[k].append(v)
    return Batch(order, tuple((a, b, w) for (a, b), w in edges.items()),
                 tuple(map(tuple, layers)), minimum)
