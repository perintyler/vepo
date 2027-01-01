"""Optimize reusable evidence when bypass masks cannot shrink."""
from dataclasses import dataclass
from math import prod

from preflight import _pack, _spread
from progress import _bits


def _radix(g, k):
    return (1 << k.bit_count()) + (k != g)


@dataclass(frozen=True)
class Protocol:
    groups: tuple
    keep: int
    gain: int
    transitions: int

    @property
    def size(self):
        return prod(_radix(g, self.keep & g) for g in self.groups)

    def _rank(self, mask):
        tag = 0
        for g in self.groups:
            k = self.keep & g
            digit = 1 << k.bit_count() if mask & g & ~k else _pack(mask, k)
            tag = tag * _radix(g, k) + digit
        return tag

    def label(self, checks, writes):
        if min(checks, writes) < 0 or checks & ~sum(self.groups) or writes & ~checks:
            raise ValueError("invalid progress")
        mask = self.keep & checks
        for g in self.groups:
            if writes & g:
                if g & ~checks:
                    raise ValueError("unchecked block")
                mask |= g
        return self._rank(mask)

    def bypass(self, tag):
        if tag < 0:
            raise ValueError("negative tag")
        out = 0
        for g in reversed(self.groups):
            k = self.keep & g
            tag, digit = divmod(tag, _radix(g, k))
            out |= g if digit == 1 << k.bit_count() else _spread(digit, k)
        if tag:
            raise ValueError("unknown tag")
        return out

    def merge(self, left, right):
        return self._rank(self.bypass(left) | self.bypass(right))


def optimize(groups, weights, labels, cap=50_000, budget=2_000_000):
    """Nonnegative gains for each check outside its block's write region."""
    groups, weights = tuple(groups), tuple(weights)
    seen = 0
    for g in groups:
        if g <= 0 or g & seen:
            raise ValueError("expected disjoint blocks")
        seen |= g
    if seen != (1 << len(weights))-1 or any(w < 0 for w in weights):
        raise ValueError("expected one nonnegative gain per file")
    if labels < 1 << len(groups):
        raise ValueError("insufficient labels")
    frontier = {1: (0, 0)}
    steps = 0
    for j, group in enumerate(groups):
        choices = [(2, 0, 0)]
        keep = gain = 0
        for i in sorted(_bits(group), key=lambda i: -weights[i]):
            keep |= 1 << i
            gain += weights[i]
            choices.append((_radix(group, keep), gain, keep))
        ceiling = labels >> (len(groups)-j-1)
        out = {}
        for count, (score, mask) in frontier.items():
            for radix, increase, selected in choices:
                steps += 1
                if steps > budget:
                    raise OverflowError("transition budget")
                states = count * radix
                if states > ceiling:
                    break
                if states not in out or out[states][0] < score+increase:
                    out[states] = score+increase, mask | selected
                    if len(out) > cap:
                        raise OverflowError("frontier budget")
        frontier = {}
        best = -1
        for count in sorted(out):
            if out[count][0] > best:
                frontier[count] = out[count]
                best = out[count][0]
    score, mask = frontier[max(frontier)]
    return Protocol(groups, mask, score, steps)
