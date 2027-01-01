"""Schedule batches of fresh trace probes under a subcube partition promise."""
from dataclasses import dataclass


@dataclass(frozen=True)
class Cell:
    mask: int
    value: int
    label: object


def _bits(x):
    while x:
        bit = x & -x
        yield bit
        x -= bit


def _inside(x, c):
    return x & c.mask == c.value


def _compatible(mask, value, c):
    return not ((value ^ c.value) & mask & c.mask)


def _volume(cells, mask, value, depth):
    # Blocked fraction relative to the supplied face in units of 2**(-depth).
    return sum(1 << (depth - (c.mask & ~mask).bit_count())
               for c in cells if _compatible(mask, value, c))


def _witness(cells, mask, value, depth):
    """Complete a non-full face, never increasing its blocked fraction."""
    touched = {}
    weights = {}
    for i, c in enumerate(cells):
        if _compatible(mask, value, c):
            free = c.mask & ~mask
            weights[i] = 1 << (depth - free.bit_count())
            for bit in _bits(free):
                touched.setdefault(bit, []).append(i)
    for bit, ids in touched.items():
        delta = sum(weights[i] if cells[i].value & bit else -weights[i] for i in ids)
        if delta < 0:
            value |= bit
        for i in ids:
            if (value ^ cells[i].value) & bit:
                weights[i] = 0
            else:
                weights[i] *= 2
    return value


def _batch(cells, all_bits, pair):
    depth = max((c.mask.bit_count() for c in cells), default=0)
    unit = 1 << depth
    mass = _volume(cells, 0, 0, depth)
    if mass == unit:
        return ()

    # Marginal blocked volume with one bit set to 1 is mass + delta.
    changes = {}
    for c in cells:
        weight = 1 << (depth - c.mask.bit_count())
        for bit in _bits(c.mask):
            changes[bit] = changes.get(bit, 0) + (weight if c.value & bit else -weight)
    fixed = point = 0
    for bit, delta in changes.items():
        if mass + abs(delta) == unit:
            fixed |= bit
            if delta < 0:
                point |= bit
    for c in cells:
        if not _compatible(fixed, point, c):
            continue
        # Find the first prefix of a blocked cell with no uncovered extension.
        prefixes = [0]
        for bit in _bits(c.mask):
            prefixes.append(prefixes[-1] | bit)
        lo, hi = 0, len(prefixes) - 1
        while hi - lo > 1:
            mid = (lo + hi) // 2
            mask = prefixes[mid]
            if _volume(cells, mask, mask & c.value, depth) == unit:
                hi = mid
            else:
                lo = mid
        a = prefixes[lo]
        b = prefixes[hi] ^ a
        return (_witness(cells, a, a & c.value, depth),
                _witness(cells, b, b & c.value, depth))

    # The remainder equals its hull. Use its antipodes.
    if not pair:
        return (point,)
    if fixed == all_bits:
        raise ValueError("advice asks for a pair in a singleton")
    return (point, point | (all_bits ^ fixed))

def discover(n, observe, *, possible=lambda k: True):
    """Observe one tuple of points per wave. Return all labeled cells.

    possible(k) must include the actual number of cells. Batches are answered
    in order by the caller. Every successful run checks disjoint coverage.
    """
    if type(n) is not int or n < 0:
        raise ValueError("expected nonnegative dimension")
    all_bits = (1 << n) - 1
    cells = []
    while True:
        points = _batch(cells, all_bits, not possible(len(cells) + 1))
        if not points:
            if not possible(len(cells)):
                raise ValueError("cell count violates advice")
            return tuple(cells)
        replies = tuple(observe(points))
        if len(replies) != len(points):
            raise ValueError("incomplete batch or extra replies")
        for x, c in zip(points, replies):
            if (not isinstance(c, Cell) or type(c.mask) is not int
                    or type(c.value) is not int or not 0 <= c.mask <= all_bits
                    or not _inside(x, c)):
                raise ValueError("invalid cell for point")
            if any(_compatible(c.mask, c.value, other) for other in cells):
                raise ValueError("overlapping cells or incorrect advice")
            cells.append(c)
