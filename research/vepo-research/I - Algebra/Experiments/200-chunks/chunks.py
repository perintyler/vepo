"""Minimal messages for binary-tree recognition of down-sets."""
from typing import NamedTuple

from progress import _bits
from residuals import upsets


class Key(NamedTuple):
    require: int
    forbid: int


def summary(down, mask, selected):
    full = (1 << len(down))-1
    if mask < 0 or mask & ~full or selected < 0 or selected & ~mask:
        raise ValueError("unknown job")
    need = 0
    for i in _bits(selected):
        need |= down[i]
    if need & mask & ~selected:
        return None
    blocked = sum(1 << i for i, x in enumerate(down) if x & mask & ~selected)
    return Key(need & ~mask, blocked & ~mask)


class Step(NamedTuple):
    left: int
    right: int
    stride: int
    table: tuple


def plan(seq, linear=False):
    """Return binary tree on the given leaves."""
    if not seq:
        raise ValueError("empty plan")
    if len(seq) == 1:
        return seq[0]
    j = len(seq)-1 if linear else len(seq)//2
    return plan(seq[:j], linear), plan(seq[j:], linear)


class Recognizer:
    """Job inputs occupy 0..n-1. Internal nodes have one dense lookup each."""
    def __init__(self, down, tree, budget=1000000):
        n = len(down)
        up = upsets(down)
        self.n = n
        self.steps = []
        self.sizes = [2]*n
        self.entries = 0

        def build(node):
            if isinstance(node, int):
                if not 0 <= node < n:
                    raise ValueError("invalid leaf")
                b = 1 << node
                if up[node] == down[node] == b:
                    self.sizes[node] = 1
                    return node, b, [(Key(0, 0), 0)], 0
                return node, b, [(Key(0, up[node] ^ b), 0),
                                 (Key(down[node] ^ b, 0), b)], 0
            left, right = node
            l, a, xs, h = build(left)
            r, b, ys, k = build(right)
            if a & b:
                raise ValueError("duplicate job")
            self.entries += len(xs)*len(ys)
            if self.entries > budget:
                raise OverflowError("table budget")
            mask = a | b
            table = []
            states = {}
            for x, i in xs:
                for y, j in ys:
                    if x.require & b & ~j or y.require & a & ~i:
                        table.append(-1)
                        continue
                    key = Key((x.require | y.require) & ~mask,
                              (x.forbid | y.forbid) & ~mask)
                    if key not in states:
                        states[key] = len(states), i | j
                    table.append(states[key][0])
            idx = n+len(self.steps)
            self.steps.append(Step(l, r, len(ys), tuple(table)))
            self.sizes.append(len(states))
            return idx, mask, [(key, rep) for key, (_, rep) in states.items()], max(h, k)+1

        _, mask, _, self.depth = build(tree)
        if mask != (1 << n)-1:
            raise ValueError("missing jobs")

    def accepts(self, selected):
        if selected < 0 or selected >> self.n:
            raise ValueError("unknown job")
        values = [selected >> i & (self.sizes[i]-1) for i in range(self.n)]
        for l, r, stride, table in self.steps:
            x = table[values[l]*stride+values[r]]
            if x < 0:
                return False
            values.append(x)
        return True
