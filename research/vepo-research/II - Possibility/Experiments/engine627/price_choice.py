"""Record Boolean argmax functions instead of full local joint scores."""

from conditioned_search import search
from migration_check import require
from residual_search import bundle
from weighted_buckets import Diagram, shift


class ChoiceDiagram(Diagram):
    def remember(self, i, joint):
        """High wins ties. Both impossible is unreachable during recovery."""
        level, low, high = self.nodes[joint[0]]
        if level != i:
            return 1, 1
        memo = {}

        def prefer(a, b):
            u, x = a
            v, y = b
            if not u or not v or u == v:
                return 1, int(not u or (v and y >= x))
            key = u, v, y-x
            if key in memo:
                return memo[key]
            k, s, t = self.nodes[u]
            j, l, h = self.nodes[v]
            if k > j:
                s = t = (u, 0)
            if j > k:
                l = h = (v, 0)
            first = prefer(s, shift(l, y-x))
            second = prefer(t, shift(h, y-x))
            if len(memo) >= 400000:
                raise OverflowError("choice budget")
            self.work.charge("compare", 1)
            memo[key] = self.make(min(k, j), first, second)
            return memo[key]

        result = prefer(low, high)
        memo.clear()
        return result

    def finish(self, buckets, archive, order, stop):
        self.compact(buckets, archive)
        residual = [edge for group in buckets.values() for edge in group]
        packets = {0: bundle(self, residual, stop, limit=14, collect_constants=True)}
        self.compact(packets, archive)
        return search(self.nodes, packets[0], order, stop, self.work)

    def recover(self, order, stop, archive, x):
        for i in range(stop-1, 0, -1):
            t, score = archive.get(i, (1, 1))
            while t >= 2:
                self.work.charge("walk", 1)
                k, lo, hi = self.nodes[t]
                t, a = hi if x[order[k-1]] else lo
                score += a
            require(t == 1 and score in (0, 1))
            x[order[i-1]] = bool(score)
