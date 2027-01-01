"""Persistent preflight evidence without breaking job atomicity."""
from library import continuation
from progress import Ideals, Progress, _bits


class History:
    def __init__(self, jobs, edges=(), limit=50_000):
        jobs = tuple(jobs)
        self.base = Progress(jobs, edges, limit)
        self.files = tuple(sorted(self.base.first, key=lambda k: (self.base.first[k], k)))
        self.owner = tuple(self.base.first[k] for k in self.files)
        self.full = (1 << len(self.files))-1
        self.groups = [0]*len(jobs)
        updates = [dict(j.updates()) for j in jobs]
        for i, j in enumerate(self.owner):
            if self.files[i] not in updates[j]:
                raise ValueError("each introduction must change its file")
            self.groups[j] |= 1 << i
        n = len(jobs)
        down = []
        self.needs = []
        for row in self.base.index.down:
            mask = 0
            for j in _bits(row):
                mask |= self.groups[j]
            self.needs.append(mask)
            down.append(row | (mask << n))
        self.down = tuple(down+[1 << (n+i) for i in range(len(self.files))])
        self.limit = limit

    def codec(self, selected):
        n = len(self.groups)
        if selected < 0 or selected & ~self.full:
            raise ValueError("unknown check")
        keep = selected << n
        for j, mask in enumerate(self.groups):
            if mask & ~selected:
                keep |= 1 << j
        return Attached(self, Ideals(self.down, keep, self.limit))


class Attached:
    def __init__(self, history, index):
        self.history = history
        self.index = index

    def label(self, checks, jobs):
        h = self.history
        if min(checks, jobs) < 0 or checks & ~h.full or jobs >> len(h.groups):
            raise ValueError("invalid masks")
        full = (checks << len(h.groups)) | jobs
        if any(h.down[j] & ~full for j in _bits(jobs)):
            raise ValueError("missing dependency")
        return self.index.rank(full & self.index.keep)

    def bypass(self, label):
        h = self.history
        x = self.index.unrank(label)
        mask = x >> len(h.groups)
        for j in _bits(x & h.base.index.keep):
            mask |= h.groups[j]
        return mask

    def repair(self, label):
        return continuation(self.history.base.target,
                            {self.history.files[i] for i in _bits(self.bypass(label))})


def choose(history, values, labels, budget=50_000):
    """Exact search with nonnegative additive gains per selected file."""
    if len(values) != len(history.files) or any(x < 0 for x in values):
        raise ValueError("invalid gains")
    base = history.base.index.size
    if labels < base:
        raise ValueError("insufficient labels")
    rows = []
    for mask in history.groups:
        if not mask:
            continue
        files = sorted(_bits(mask), key=lambda i: -values[i])
        cost = history.codec(1 << files[0]).index.size-base
        if base + cost <= labels:
            rows.append((cost, files))
    best = (0, 0)
    visited = 0

    def visit(j, tag_count, gain, selected):
        nonlocal best, visited
        best = max(best, (gain, selected))
        for k in range(j, len(rows)):
            cost, files = rows[k]
            mask, score, current = selected, gain, tag_count
            for i in files:
                if current + cost > labels:
                    break
                visited += 1
                if visited > budget:
                    raise OverflowError("selection budget")
                mask |= 1 << i
                score += values[i]
                current = history.codec(mask).index.size
                if current > labels:
                    break
                visit(k+1, current, score, mask)
    visit(0, base, 0, 0)
    return best, visited
