"""Optimize foreign Hasse charges with port-restricted predecessor histories."""
from typing import NamedTuple

from consider import generators
from progress import _bits
from residuals import upsets


class Optimum(NamedTuple):
    price: int
    order: tuple
    moves: int
    discarded: int
    peak: int
    width: int


class Meter:
    def __init__(self, down, owners):
        if len(down) != len(owners):
            raise ValueError("assignment")
        self.down = tuple(down)
        index = {t: i for i, t in enumerate(dict.fromkeys(owners))}
        self.team = [index[t] for t in owners]
        self.empty = (0,)*len(index)
        self.foreign = [0]*len(down)
        for i, j in generators(self.down):
            if owners[i] != owners[j]:
                self.foreign[j] |= 1 << i
        self.out = upsets(self.foreign)

    def advance(self, prefix, ports, rows, j):
        """Rows for owner tips then rows for ports in increasing job index."""
        after = prefix | 1 << j
        if after == prefix or self.down[j] & ~after:
            raise ValueError("illegal step")
        t = self.team[j]
        k = len(self.empty)
        sources = dict(zip(_bits(ports), rows[k:], strict=True))
        incoming = self.foreign[j]
        paid = rows[t]
        keep = ports
        for i in _bits(incoming):
            paid |= sources[i] ^ (1 << i)
            if not self.out[i] & ~after:
                keep ^= 1 << i
        if self.out[j]:
            keep |= 1 << j
        tip = (paid | incoming | (1 << j)) & keep
        sources[j] = tip
        updated = [x & keep for x in rows[:k]]
        updated[t] = tip
        updated.extend(sources[i] & keep for i in _bits(keep))
        return keep, tuple(updated), (incoming & ~paid).bit_count()


def includes(a, b):
    return all(not y & ~x for x, y in zip(a, b, strict=True))


def optimize(down, owners, seq, *, block=None, limit=30000, comparisons=1000000):
    """Exact over permutations within consecutive blocks of a legal sequence."""
    m = Meter(down, owners)
    n = len(down)
    if sorted(seq) != list(range(n)) or block is not None and block < 1:
        raise ValueError("invalid sequence or block")
    mask = 0
    for i in seq:
        mask |= 1 << i
        if down[i] & ~mask:
            raise ValueError("illegal order")
    size = block or max(1, n)
    level = {0: (0, [(m.empty, 0, ())])}
    moves = dropped = width = 0
    peak = 1
    for pos in range(n):
        if pos % size == 0:
            pool = sum(1 << i for i in seq[pos:pos+size])
        out = {}
        for prefix, (ports, states) in level.items():
            for j in _bits(pool & ~prefix):
                nxt = prefix | 1 << j
                if down[j] & ~nxt:
                    continue
                for rows, cost, path in states:
                    moves += 1
                    if moves > limit:
                        raise OverflowError("transitions")
                    keep, key, price = m.advance(prefix, ports, rows, j)
                    width = max(width, keep.bit_count())
                    _, target = out.setdefault(nxt, (keep, []))
                    value = cost+price
                    comparisons -= 2*len(target)
                    if comparisons < 0:
                        raise OverflowError("dominance comparisons")
                    if any(c <= value and includes(r, key) for r, c, _ in target):
                        dropped += 1
                        continue
                    before = len(target)
                    target[:] = [(r, c, p) for r, c, p in target
                                 if c < value or not includes(key, r)]
                    dropped += before-len(target)
                    target.append((key, value, path+(j,)))
        level = out
        peak = max(peak, sum(len(s) for _, s in level.values()))
    _, price, order = level[mask][1][0]
    return Optimum(price, order, moves, dropped, peak, width)
