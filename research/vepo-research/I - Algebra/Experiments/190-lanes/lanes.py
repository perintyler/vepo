"""Merge ideal projections by independent bounded tables."""
from functools import lru_cache

from progress import Ideals, _bits


def balance(down, keep, lanes, penalty=1, budget=50000):
    """Try a high-incomparability-first split. Penalty is relative to marginal cost."""
    if lanes <= 0 or keep < 0 or keep >> len(down) or penalty < 0:
        raise ValueError("invalid partition inputs")
    pts = list(_bits(keep))
    inc = {i: sum(1 << j for j in pts if not (down[i] >> j | down[j] >> i) & 1)
           for i in pts}

    @lru_cache(None)
    def count(s):
        if not s:
            return 1
        bit = s & -s
        i = bit.bit_length()-1
        return count(s ^ bit)+count(s & inc[i])

    masks = [0]*lanes
    costs = [1]*lanes
    for i in sorted(pts, key=lambda j: -inc[j].bit_count()):
        budget -= lanes
        if budget < 0:
            raise OverflowError("candidate budget")
        j = min(range(lanes), key=lambda v: count(masks[v] & inc[i])+penalty*costs[v])
        costs[j] += count(masks[j] & inc[i])
        masks[j] |= 1 << i
    return tuple(masks), tuple(costs)


class Registers:
    """Each component uses its own ideal rank. Inputs must be valid ideals."""
    def __init__(self, down, keep, masks, bits=8, budget=1_000_000):
        if not 1 <= bits <= 8:
            raise ValueError("expected up to byte-wide registers")
        self.indices = []
        self.tables = []
        seen = 0
        for s in masks:
            if seen & s or s < 0 or s & ~keep:
                raise ValueError("invalid overlap or unknown job")
            seen |= s
            ix = Ideals(down, s)
            if ix.size > 1 << bits:
                raise ValueError("register too small")
            budget -= ix.size**2
            if budget < 0:
                raise OverflowError("table budget")
            masks_by_tag = [ix.unrank(t) for t in range(ix.size)]
            tags = {v: i for i, v in enumerate(masks_by_tag)}
            self.indices.append(ix)
            self.tables.append(bytes(tags[x | y] for x in masks_by_tag for y in masks_by_tag))
        if seen != keep:
            raise ValueError("uncovered jobs")

    def encode(self, mask):
        return bytes(ix.rank(mask & ix.keep) for ix in self.indices)

    def decode(self, tags):
        if len(tags) != len(self.indices):
            raise ValueError("wrong report length")
        return sum(ix.unrank(t) for ix, t in zip(self.indices, tags))

    def merge(self, a, b):
        if len(a) != len(self.indices) or len(b) != len(a):
            raise ValueError("wrong report length")
        if any(not 0 <= i < ix.size or not 0 <= j < ix.size
               for ix, i, j in zip(self.indices, a, b)):
            raise ValueError("invalid local tag")
        return bytes(z[i*ix.size+j] for ix, z, i, j in zip(self.indices, self.tables, a, b))
