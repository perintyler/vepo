"""Exact progress projections for ordered families of report recipients."""
from attached import Attached
from progress import Ideals


class Grades:
    def __init__(self, history, selections, edges):
        """Observers ordered coarse to fine. Each edge (a,b) permits b to supply a."""
        self.selections = tuple(selections)
        n = len(history.groups)
        parents = [[] for _ in self.selections]
        for a, b in edges:
            if not 0 <= a < b < len(parents):
                raise ValueError("expected coarse-to-fine topological order")
            parents[b].append(a)
        self.codes = []
        for i, s in enumerate(self.selections):
            if s < 0 or s & ~history.full:
                raise ValueError("unknown file")
            keep = s << n
            for j, group in enumerate(history.groups):
                if group & ~s:
                    keep |= 1 << j
            for a in parents[i]:
                if self.selections[a] & ~s:
                    raise ValueError("a required recipient has additional checks")
                keep |= self.codes[a].index.keep
            self.codes.append(Attached(history, Ideals(history.down, keep, history.limit)))

    def convert(self, source, target, tag):
        """Any supported mask restriction, including an unrequested one."""
        if min(source, target) < 0 or max(source, target) >= len(self.codes):
            raise ValueError("unknown observer")
        a = self.codes[source].index
        b = self.codes[target].index
        if b.keep & ~a.keep:
            raise ValueError("report loses a required coordinate")
        return b.rank(a.unrank(tag) & b.keep)
