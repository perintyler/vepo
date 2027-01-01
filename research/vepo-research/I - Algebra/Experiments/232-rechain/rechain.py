"""Recompile distributed readiness under per-team serial refinements."""
from typing import NamedTuple

from ports import Ports
from progress import _bits


class Chain(NamedTuple):
    order: tuple
    covers: tuple
    local: tuple
    foreign: tuple

    @property
    def price(self):
        return len(self.foreign)


def chain(down, owners, seq, *, ports=None):
    """Reflexive down masks. Optional Ports must describe this same poset."""
    if len(owners) != len(down) or sorted(seq) != list(range(len(down))):
        raise ValueError("invalid owner or job list")
    if ports is None:
        ports = Ports(down)
    last = {}
    order = [0]*len(down)
    covers = [0]*len(down)
    prefix = 0
    local = []
    foreign = []
    for j in seq:
        prefix |= 1 << j
        if down[j] & ~prefix:
            raise ValueError("illegal order")
        t = owners[j]
        candidates = ports.parents[j]
        if t in last:
            candidates |= 1 << last[t]
            local.append((last[t], j))
        last[t] = j
        ancestors = 0
        for i in _bits(candidates):
            ancestors |= order[i] ^ (1 << i)
        covers[j] = candidates & ~ancestors
        order[j] = ancestors | candidates | (1 << j)
        foreign.extend((i, j) for i in _bits(covers[j]) if owners[i] != t)
    return Chain(tuple(order), tuple(covers), tuple(local), tuple(foreign))
