"""Universal transports restricted to feasible decision settings."""

from dataclasses import dataclass
from itertools import combinations

from orbit import alignments
from refine import Failure, normal


@dataclass(frozen=True)
class Copy:
    size: int
    output_size: int
    spans: tuple

    def apply(self, values, default=None):
        """Fill unseen target slots with the provided alphabet token."""
        if len(values) != self.size:
            raise ValueError('wrong source size')
        out = [default] * self.output_size
        for a, b, w in self.spans:
            out[b:b + w] = values[a:a + w]
        return tuple(out)


def ideal_suite(names, requires):
    """requires gives (event, prerequisite) pairs on a finite acyclic relation."""
    down = {i: {i} for i in names}
    for i, j in requires:
        if i not in down or j not in down:
            raise ValueError('undeclared event')
        down[i].add(j)
    for j, cone in down.items():
        for reach in down.values():
            if j in reach:
                reach.update(cone)
    if any(i != j and i in down[j] for i, cone in down.items() for j in cone):
        raise ValueError('cyclic prerequisites')
    return tuple(dict.fromkeys([frozenset(), frozenset(down), *map(frozenset, down.values())]))


def context_suite(names, feasible):
    """Retain a spanning set of degree-two rows over the binary field."""
    order = dict.fromkeys(names)
    linear = list(order)
    pairs = list(combinations(order, 2))
    pivots = {}
    selected = []
    for mask in feasible:
        mask = frozenset(mask)
        if not mask <= order.keys():
            raise ValueError('undeclared event')
        row = 1
        for i in linear:
            row = (row << 1) | (i in mask)
        for i, j in pairs:
            row = (row << 1) | (i in mask and j in mask)
        while row:
            k = row.bit_length()
            if k not in pivots:
                pivots[k] = row
                selected.append(mask)
                break
            row ^= pivots[k]
    return tuple(selected)


def contextual(first, second, settings):
    """Decide universal transport on the provided masks.

    Include every tested name in the universe when generating a suite.
    If a mask omits a name that decision is off.
    """
    p = tuple(map(tuple, first))
    q = tuple(map(tuple, second))
    normal(p)
    normal(q)
    size = sum(sum(g if len(g) == 1 else g[1:]) for g in p)
    n, tests = alignments(p, q, map(frozenset, settings))
    runs = []
    for s, edges in tests.items():
        if edges is None:
            return Failure((s,), None)
        runs.extend((b - size, a, w, s) for a, b, w in edges)
    spans = []
    end = 0
    for b, a, w, s in sorted(runs, key=lambda e: e[0]):
        if b < end and a - b != offset:
            return Failure((last, s), a)
        if b + w <= end:
            continue
        if spans and b <= end and a - b == offset:
            x, y, _ = spans.pop()
            spans.append((x, y, b + w - y))
        else:
            spans.append((a, b, w))
        offset = a - b
        last = s
        end = b + w
    return Copy(size, n - size, tuple(spans))


def obstruction(names, feasible, sample):
    """Return two distinguishing schemas for incomplete samples, else None.

    Exact exponential check on explicit finite mask sets. An obstruction
    (P,Q) means universal conversion succeeds on sample but fails on feasible.
    """
    from itertools import chain
    names = tuple(dict.fromkeys(names))
    F = set(map(frozenset, feasible))
    S = set(map(frozenset, sample))
    if not S <= F or not set(chain.from_iterable(F)) <= set(names):
        raise ValueError('invalid sample or undeclared name')

    def slot(i, bit):
        return (i, 1 - bit, bit)

    for f in F - S:
        guards = [slot(i, int(i in f)) for i in names]
        hit = [{s for s in S if (i in s) == (i in f)} for i in names]
        for g, masks in zip(guards, hit):
            if not masks:
                return (), (g,)
        for i, j in combinations(range(len(names)), 2):
            if not hit[i] & hit[j]:
                return (guards[i], guards[j]), (guards[j], guards[i])
        # Find coordinates where each sample differs from f exactly once.
        for selection in range(1 << len(names)):
            left = S.copy()
            for i in range(len(names)):
                if selection >> i & 1:
                    column = S - hit[i]
                    if not column <= left:
                        break
                    left -= column
            else:
                if not left:
                    q = tuple(slot(x, int(x not in f)) for i, x in enumerate(names)
                              if selection >> i & 1)
                    return ((1,),), q
    return None
