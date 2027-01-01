"""Worst-case directed changes for a fixed one-way cut."""
from typing import NamedTuple

from cutrank import family
from progress import _bits


class Price(NamedTuple):
    labels: int
    worst: int
    producer: tuple
    matching: tuple
    moves: int


def signature(rows, completed):
    """Canonical mask of remotely enabled jobs, indexed by consumer job."""
    return sum(1 << j for j, need in rows.items() if not need & ~completed)


def price(down, first, budget=30000):
    if first < 0 or first >> len(down) or any(down[i] & ~first for i in _bits(first)):
        raise ValueError("producer team must be an ideal")
    row = {x & first: j for j, x in enumerate(down) if not first >> j & 1 and x & first}
    states, moves = family(row, budget)
    length = {0: 0}
    prev = {}
    for s in sorted(states, key=lambda x: (x.bit_count(), x)):
        for r in row:
            moves += 1
            if moves > budget:
                raise OverflowError("union transitions")
            t = s | r
            if t != s and length.get(t, -1) < length[s]+1:
                length[t] = length[s]+1
                prev[t] = s, row[r]
    top = max(states, key=int.bit_count)
    path = []
    t = top
    while t:
        s, j = prev[t]
        path.append((t ^ s, j))
        t = s
    seq = []
    matching = []
    for group, j in reversed(path):
        seq.extend(sorted(_bits(group), key=lambda i: down[i].bit_count()))
        matching.append((seq[-1], j))
    seq.extend(sorted(_bits(first ^ top), key=lambda i: down[i].bit_count()))
    return Price(len(states), length[top], tuple(seq), tuple(matching), moves)
