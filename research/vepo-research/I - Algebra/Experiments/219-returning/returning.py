"""Exact per-channel pricing with free external information and packing certificates."""
from channels import Channels
from progress import _bits


def foreign_paths(down, teams):
    """For each u, sender ancestors p with p < foreign < u."""
    masks = {}
    for i, a in enumerate(teams):
        masks[a] = masks.get(a, 0) | (1 << i)
    result = []
    for u, a in enumerate(teams):
        prior = 0
        for x in _bits(down[u] & ~masks[a]):
            prior |= down[x]
        result.append(prior & masks[a])
    return result


def obstruction(down, mask, via, c, d):
    """Some order returns its last direct parent before the last prerequisite."""
    maximal = d
    for v in _bits(d):
        maximal &= ~(down[v] ^ (1 << v))
    for u in _bits(mask):
        for p in _bits(via[u] & c):
            for last in _bits(maximal & ~c & ~down[u]):
                return p, u, last
    return None


class Pricing:
    def __init__(self, down, teams, trace):
        self.base = Channels(down, teams, trace)
        self.via = foreign_paths(down, teams)
        self.lower = {}
        self.upper = {}
        self.possible = {}
        self.observed = set()
        rank = {i: k for k, i in enumerate(trace)}
        for ch, tests in self.base.tests.items():
            mask = self.base.masks[ch[0]]
            returned = {}
            past = 0
            for i in trace:
                if mask >> i & 1:
                    past |= self.via[i]
                    returned[i] = past
            low, high = [], []
            for t in sorted(tests, key=lambda t: rank[t.last.bit_length()-1]):
                last = t.last.bit_length()-1
                direct = max(_bits(t.direct), key=rank.__getitem__)
                live = t.direct & ~returned[last]
                witness = obstruction(down, mask, self.via, t.direct, t.need)
                if witness:
                    self.possible[ch, t.job] = witness
                if not live >> direct & 1:
                    self.observed.add((ch, t.job))
                if not high or rank[direct] > rank[high[-1][1]]:
                    high.append((direct, last))
                if live:
                    p = max(_bits(live), key=rank.__getitem__)
                    if not low or rank[p] > rank[low[-1][1]]:
                        low.append((p, last))
            self.lower[ch] = low
            self.upper[ch] = high

    def bounds(self):
        return sum(map(len, self.lower.values())), sum(map(len, self.upper.values()))


def separated():
    """x before f before u. A second team must independently report q."""
    return [1, 3, 7, 8, 24, 57], [0, 1, 0, 0, 2, 3]
