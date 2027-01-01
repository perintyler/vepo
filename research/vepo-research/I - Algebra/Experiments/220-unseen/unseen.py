"""Polynomial sufficient certificates for online optimality on every legal order."""
from ports import Ports
from progress import _bits
from residuals import upsets
from returning import Pricing


def triples(test, mask, down, via):
    maximal = test.need
    for i in _bits(test.need):
        maximal &= ~(down[i] ^ (1 << i))
    for u in _bits(mask):
        for p in _bits(via[u] & test.direct):
            for d in _bits(maximal & ~test.direct & ~down[u]):
                yield p, u, d


def certify(down, teams, trace):
    """None means unknown. A dictionary records how each exception was paid."""
    pricing = Pricing(down, teams, trace)
    ports = Ports(down)
    up = upsets(down)
    cases = {}
    tests, masks = pricing.base.tests, pricing.base.masks
    for (a, r), j in pricing.possible:
        if sum(receiver == r for (_, receiver), _ in pricing.possible) > 1:
            return None
        channel = tests[a, r]
        t = next(t for t in channel if t.job == j)
        inside = next((s.job for s in channel if s.job != j and not s.need & ~t.need
                       and not t.direct & ~ports.lower(s.direct)), None)
        if inside is not None:
            cases[a, r, j] = ("contained", inside)
            continue
        paid = []
        for p, u, d in triples(t, masks[a], down, pricing.via):
            before = masks[a] & ~up[d]
            external = ports.lower(before) & up[p] & ~masks[a]
            if external.bit_count() != 1:
                return None
            x = external.bit_length()-1
            b = teams[x]
            if b == r or up[p] & masks[b] & ~up[d] != external:
                return None
            required = down[j] | ports.lower(before | (1 << d))
            if required & masks[b] & ~down[x]:
                return None
            for s in tests.get((b, r), ()):
                if s.need & ~(down[x] ^ external) and not s.direct & up[d]:
                    return None
            paid.append((p, u, d, x))
        if not paid:
            raise AssertionError("lost obstruction")
        cases[a, r, j] = ("separate", tuple(paid))
    return cases


class Delegate:
    """Live add-only execution. Outgoing choices consult only local knowledge."""
    def __init__(self, down, teams, trace):
        from channels import Channels
        self.base = Channels(down, teams, trace)
        self.ports = Ports(down)
        self.up = upsets(down)
        self.known = dict.fromkeys(self.base.masks, 0)
        self.sent = dict.fromkeys(self.base.tests, 0)
        self.done = 0

    def backed(self, a, r, p):
        facts = self.known[a]
        if facts & self.base.masks[r] & self.up[p]:
            return True
        for (b, s), tests in self.base.tests.items():
            if b != a and s == r:
                for t in tests:
                    if t.direct & self.up[p] and not t.need & ~facts:
                        return True
        return False

    def step(self, v):
        if self.done >> v & 1 or self.ports.down[v] & ~(self.done | (1 << v)):
            raise ValueError("illegal completion")
        self.done |= 1 << v
        a = self.base.owners[v]
        self.known[a] |= self.ports.down[v]
        result = {}
        for ch, tests in self.base.tests.items():
            if ch[0] != a:
                continue
            if any(not self.backed(a, ch[1], p)
                   for t in tests if not t.need & ~self.known[a]
                   for p in _bits(t.direct & ~self.sent[ch])):
                result[ch] = self.sent[ch] = self.known[a]
        return result

    def permits(self, j):
        r = self.base.owners[j]
        facts = self.known[r]
        for (a, s), msg in self.sent.items():
            if s == r:
                facts |= msg
        return not self.done >> j & 1 and not self.ports.parents[j] & ~facts
