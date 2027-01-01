"""Finest Cartesian blocks under an arbitrary public join homomorphism."""
from functools import reduce
from operator import and_

from progress import _bits


def factors(down, closed):
    """Given the intersection-closed family of fiber maxima, return private blocks."""
    full = (1 << len(down))-1
    family = set(closed)
    if full not in family or any(s < 0 or s & ~full or any(
            down[i] & ~s for i in _bits(s)) for s in family):
        raise ValueError("expected ideals including top")
    if any(s & t not in family for s in family for t in family):
        raise ValueError("expected intersection closure")

    blocks = [1 << i for i in range(len(down))]
    def link(s):
        if not s:
            return
        merged = 0
        for i in _bits(s):
            merged |= blocks[i]
        for i in _bits(merged):
            blocks[i] = merged

    variable = 0
    order = sorted(family, key=int.bit_count, reverse=True)
    for d in order:
        lower = []
        for e in order:
            if e != d and not e & ~d and all(e & ~y for y in lower):
                lower.append(e)
        forced = 0
        for e in lower:
            forced |= reduce(and_, (down[i] for i in _bits(d ^ e)))
        free = d ^ forced
        variable |= free
        for i in _bits(free):
            link(down[i] & free)
        for e in lower:
            if not forced & ~e:
                diff = d ^ e
                link(sum(1 << i for i in _bits(diff) if down[i] & diff == 1 << i))
    return tuple(sorted({blocks[i] for i in _bits(variable)}))
