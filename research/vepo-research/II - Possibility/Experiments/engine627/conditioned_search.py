"""Best-first search under the signs implied by residual factor domains."""

from heapq import heappop, heappush
from itertools import chain

from migration_check import require
from residual_search import Infeasible


class Blocks:
    """Intern consecutive blocks. Lexicographic ordering and duplicates survive."""

    def __init__(self, work):
        self.work = work
        self.index = {}

    def key(self, row):
        out = []
        self.work.charge("intern", len(row))
        for j in range(0, len(row), 8):
            block = row[j:j+8]
            if block not in self.index:
                self.work.charge("blocks", 1, 400000)
                self.work.charge("cells", len(block), 2000000)
                self.index[block] = block
            out.append(self.index[block])
        return tuple(out)


class Bounds:
    def __init__(self, nodes, start, work):
        self.nodes, self.start, self.work = nodes, start, work
        self.memo = {}
        self.potential = [None, 0]
        self.support = [0, 0]
        self.forced = [(0, 0), (0, 0)]
        for k, lo, hi in nodes[2:]:
            self.potential.append(max(self.potential[t]+a for t, a in (lo, hi) if t))
            if k < start:
                self.support.append(0)
                self.forced.append((0, 0))
                continue
            bit = 1 << (k-start)
            a, b = lo[0], hi[0]
            self.support.append(bit | self.support[a] | self.support[b])
            left, right = self.forced[a], self.forced[b]
            if not a:
                signs = right[0], right[1] | bit
            elif not b:
                signs = left[0] | bit, left[1]
            else:
                signs = left[0] & right[0], left[1] & right[1]
            self.forced.append(signs)

    def restrict(self, t, off, on):
        """Return the best score and signs common to every feasible suffix."""
        off &= self.support[t]
        on &= self.support[t]
        if not (off | on):
            return self.potential[t], *self.forced[t]
        key = t, off, on
        if key in self.memo:
            return self.memo[key]
        self.work.charge("condition", 1, 400000)
        k, lo, hi = self.nodes[t]
        bit = 1 << (k-self.start)
        best = None
        neg = pos = 0
        for value, ((child, add), exclude) in enumerate(((lo, on), (hi, off))):
            if not child or exclude & bit:
                continue
            score, left, right = self.restrict(child, off, on)
            if score is None:
                continue
            if value:
                right |= bit
            else:
                left |= bit
            if best is None:
                neg, pos = left, right
                best = score+add
            else:
                neg &= left
                pos &= right
                best = max(best, score+add)
        self.memo[key] = best, neg, pos
        return self.memo[key]

    def loss(self, items):
        """Propagate to closure. The resulting conditional maxima give a bound."""
        self.work.charge("probe", len(items))
        off = on = 0
        for t in items:
            a, b = self.forced[t]
            off |= a
            on |= b
            if off & on:
                self.work["pruned"] += 1
                return None
        while True:
            before = off, on
            loss = 0
            self.work.charge("round", len(items))
            for t in items:
                m, left, right = self.restrict(t, off, on)
                off |= left
                on |= right
                if m is None or off & on:
                    self.work["local_conflict"] += 1
                    return None
                loss += self.potential[t]-m
            if before == (off, on):
                return loss


def search(nodes, edges, order, start, work):
    if any(not t for t, _ in edges):
        raise Infeasible()
    bounds = Bounds(nodes, start, work)
    potential = bounds.potential
    upper = sum(a + potential[t] for t, a in edges)
    roots = [t for t, _ in edges if t > 1]
    work["remaining"] = len(roots)
    blocks = Blocks(work)
    dist = {}
    queue = []

    def push(items, cost, bits, previous=0):
        row = sorted(items, key=lambda t: (nodes[t][0], t))
        state = blocks.key(tuple(row))
        if state in dist and dist[state] <= cost:
            return
        penalty = bounds.loss(items)
        if penalty is None:
            return
        require(penalty >= 0 and cost+penalty >= previous)
        work.charge("push", 1, 200000)
        work.charge("cells", len(state), 2000000)
        work.charge("flat", len(row))
        dist[state] = cost
        level = nodes[row[0]][0] if row else len(order)+1
        heappush(queue, (cost+penalty, -level, state, bits, cost))

    push(roots, 0, 0)
    while queue:
        prev, negative_level, state, bits, cost = heappop(queue)
        if dist[state] != cost:
            continue
        state = tuple(chain.from_iterable(state))
        if not state:
            x = {order[j-1]: bool(bits >> (j-start) & 1) for j in range(start, len(order)+1)}
            return upper-cost, x
        work.charge("expanded", 1)
        k = -negative_level
        require(start <= k <= len(order))
        for value in (0, 1):
            children = []
            loss = 0
            i = 0
            while i < len(state) and nodes[state[i]][0] == k:
                t = state[i]
                child, offset = nodes[t][value+1]
                if not child:
                    break
                loss += potential[t] - (offset + potential[child])
                if child > 1:
                    children.append(child)
                i += 1
            else:
                require(loss >= 0)
                work.charge("moves", len(state))
                children.extend(state[i:])
                push(children, cost+loss, bits | (value << (k-start)), prev)
    raise Infeasible()
