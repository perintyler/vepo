"""Compile delayed evidence using only closure witnesses for each cover."""
from typing import NamedTuple

from delayed import Evidence
from progress import _bits


class Rule(NamedTuple):
    claim: int
    need: int
    missing: int
    point: int
    cone: int


class Relays(Evidence):
    def __init__(self, down, owners, trace):
        super().__init__(down, owners, trace)
        self.rules = {}
        for j, r in enumerate(owners):
            for p in _bits(self.ports.parents[j] & ~self.teams[r]):
                self._compile(j, p, r)

    def _compile(self, j, p, r):
        x = self.ports.down[j] ^ (1 << j)
        cone = self.up[p]
        while not x & cone & self.teams[r]:
            extend = 0
            exceptions = []
            for a, mask in self.teams.items():
                need = mask & x
                if not need & cone:
                    continue
                prefix = self._latest(need)
                first = min(_bits(need & cone), key=self.rank.__getitem__)
                candidates = ((prefix & ~self.prefix[first]) | (1 << first)) & self.schedule[r]
                if candidates:
                    bit = candidates & -candidates
                    self.rules.setdefault((r, a), []).append(Rule(1 << p, need, 0, bit, cone))
                    return
                if prefix != need:
                    extend |= prefix
                    rule = Rule(1 << p, need, prefix & ~need, 0, cone)
                    exceptions.append(((r, a), rule))
            if not extend:
                raise ValueError("missing closure witness")
            for channel, rule in exceptions:
                self.rules.setdefault(channel, []).append(rule)
            x |= self.ports.lower(extend)

    def message(self, r, a, own):
        if r == a or own < 0 or own & ~self.teams[a]:
            raise ValueError("invalid sender projection")
        facts = 0
        for claim, need, missing, point, cone in self.rules.get((r, a), ()):
            if point:
                if own & cone and (own & point or not need & ~own):
                    facts |= claim
            elif not need & ~own and missing & ~own:
                facts |= claim
        return facts


def reduction(n, sets, targets=1):
    """Height-three job instance from a coverable set system of n elements."""
    full = (1 << n)-1
    if n < 1 or targets < 1 or any(not s or s & ~full for s in sets):
        raise ValueError("invalid system")
    reached = 0
    down = []
    owners = []

    def create(a, predecessors):
        lo = 1 << len(down)
        for i in predecessors:
            lo |= down[i]
        down.append(lo)
        owners.append(a)
        return len(down)-1

    for i in range(n):
        create(i, ())
    for j, s in enumerate(sets):
        create(n+j, _bits(s))
        reached |= s
    if reached != full:
        raise ValueError("not coverable")
    for i in range(n):
        create(i, (n+j for j, s in enumerate(sets) if s >> i & 1))
    r = [create(i, ()) for i in range(n)]
    q = create(n+len(sets), r)
    for j in range(targets):
        create(n+len(sets)+1+j, [*range(n), q])
    return tuple(down), tuple(owners), tuple(range(len(down)))
