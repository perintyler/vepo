"""Offline lane placement for a fixed partition of sites into equal transactions."""

from functools import cache


def lane_count(arity):
    """Width for one batch of divergence reports, for transaction sizes 2..12."""
    if type(arity) is not int or not 2 <= arity <= 12:
        raise ValueError("expected an integer transaction size from 2 to 12")
    half = arity // 2
    return 3 << (half - 1) if arity % 2 else 1 << half


@cache
def _palette(arity):
    # Keys encode a binary path with a leading sentinel bit, root = 1.
    if arity == 1:
        return (0, 0)
    width = lane_count(arity)
    child = _palette(arity - 1)
    first_use = {}
    colors = [0, 0]
    first_use[0] = 0
    for depth in range(1, arity):
        start = 1 << (depth - 1)
        layer = child[start:2 * start]
        for color in (*layer, *(width - 1 - c for c in layer)):
            colors.append(first_use.setdefault(color, len(first_use)))
    return tuple(colors)


def split_lanes(arity, masks):
    """Decode a tuple of site masks. Bit j denotes a partner differing first at j.

    Number bits from the least significant end. First means most significant
    differing bit. The caller guarantees one consistent partition.
    """
    lane_count(arity)
    if type(masks) is not tuple or not masks or len(masks) % arity:
        raise ValueError("expected a nonempty tuple covering whole transactions")
    bits = (len(masks) - 1).bit_length()
    palette = _palette(arity)
    lanes = []
    for site, mask in enumerate(masks):
        if (type(mask) is not int or mask <= 0 or mask.bit_length() > bits
                or mask.bit_count() >= arity):
            raise ValueError("invalid divergence mask")
        path = 1
        available = 0
        while mask:
            j = mask.bit_length() - 1
            start = ((site >> j) ^ 1) << j
            count = min(1 << j, len(masks) - start)
            if count <= 0:
                raise ValueError("empty divergence pool")
            available += count
            path = (path << 1) | ((site >> j) & 1)
            mask ^= 1 << j
        if available < arity - 1:
            raise ValueError("too few possible partners")
        lanes.append(palette[path])
    return tuple(lanes)


def rank_lanes(size, arity, query):
    """Return within-transaction ranks using floor(arity / 2) adaptive batches.

    query(active, both) receives the remaining sites in order. Return a tuple
    in that order with bit 0 for an earlier active partner and, only when both
    is true, bit 1 for a later active partner.
    """
    lane_count(arity)
    if type(size) is not int or size <= 0 or size % arity:
        raise ValueError("size must cover whole transactions")
    groups = size // arity
    active = tuple(range(size))
    ranks = [None] * size
    for offset in range(arity // 2):
        both = arity - 2 * offset > 2
        replies = query(active, both)
        valid = (1, 2, 3) if both else (0, 1)
        if (type(replies) is not tuple or len(replies) != len(active)
                or any(type(r) is not int or r not in valid for r in replies)):
            raise ValueError("invalid batch")
        if replies.count(2 if both else 0) != groups or replies.count(1) != groups:
            raise ValueError("wrong number of transaction endpoints")
        remaining = []
        for site, reply in zip(active, replies):
            if reply == 3:
                remaining.append(site)
            elif reply == 1:
                ranks[site] = arity - 1 - offset
            else:
                ranks[site] = offset
        active = tuple(remaining)
    for site in active:
        ranks[site] = arity // 2
    return tuple(ranks)
