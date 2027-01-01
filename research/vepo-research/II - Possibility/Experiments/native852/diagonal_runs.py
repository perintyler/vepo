"""Pareto sets of integer pairs as runs (low, high, total) on x + y = total."""

from heapq import heappop, heappush

from migration_check import require


def sweep(items, work):
    """Return the exact nondominated union, discarding multiplicity."""
    if len(items) < 2:
        return items
    work.charge("run_order", len(items)*len(items).bit_length())
    events = {}
    for low, high, total in items:
        events.setdefault(low, []).append((total, high))
        events.setdefault(high+1, [])
    cuts = sorted(events)
    active = []
    result = []
    best = None
    for a, b in zip(cuts, cuts[1:]):
        for pair in events[a]:
            heappush(active, pair)
        while active and active[0][1] < a:
            heappop(active)
        if not active:
            continue
        # On [a,b) the smallest y is total-x. It must beat every previous y.
        total = active[0][0]
        start = a if best is None else max(a, total-best+1)
        if start >= b:
            continue
        if result and result[-1][2] == total and result[-1][1]+1 == start:
            start = result.pop()[0]
        result.append((start, b-1, total))
        best = total-b+1
    return result


class RunProof:
    """Keep product origins separately. One merged interval can have many origins."""

    def __init__(self, work):
        self.work = work
        self.runs = []
        self.links = []
        self.unit = self.leaf(0, 0)

    def _create(self, pieces, arcs):
        self.work.charge("proof", 1, 200000)
        self.work.charge("retained", len(pieces), 2000000)
        self.links.append(arcs)
        self.runs.append(pieces)
        return len(self.runs)-1

    def leaf(self, x, y):
        return self._create([(x, x, x+y)], ())

    def size(self, node):
        return sum(h-l+1 for l, h, _ in self.runs[node])

    def union(self, arcs):
        items = []
        for left, right, x, y, _ in arcs:
            size = len(self.runs[left])*len(self.runs[right])
            self.work.charge("run_pairs", size)
            if len(items)+size > 100000:
                raise OverflowError("run sweep scratch")
            for a, b, s in self.runs[left]:
                for c, d, t in self.runs[right]:
                    items.append((a+c+x, b+d+x, s+t+x+y))
        require(items)
        return self._create(sweep(items, self.work), arcs)

    def _split(self, node, u, total):
        for left, right, x, y, mask in self.links[node]:
            self.work.charge("trace_pairs", len(self.runs[left])*len(self.runs[right]))
            for a, b, s in self.runs[left]:
                for c, d, t in self.runs[right]:
                    if a+c <= u-x <= b+d and s+t+x+y == total:
                        i = max(a, u-x-d)
                        return mask, (left, i, s), (right, u-x-i, t)
        raise ValueError("no proof of requested pair")

    def trace(self, root, x, y):
        todo = [(root, x, x+y)]
        answer = 0
        while todo:
            node, u, total = todo.pop()
            self.work.charge("trace", 1, 2000000)
            if self.links[node]:
                mask, left, right = self._split(node, u, total)
                answer |= mask
                todo.extend([left, right])
            else:
                require(self.runs[node] == [(u, u, total)])
        return answer

    def closest(self, root):
        """Minimize radius, total distance, then first distance without expanding runs."""
        def candidate(low, high, total):
            x = min(high, max(low, total//2))
            return max(x, total-x), total, x

        _, total, x = min(candidate(*r) for r in self.runs[root])
        return x, total-x
