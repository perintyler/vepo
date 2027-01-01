"""Certified empirical early-chain selection from complete labeled tapes."""

from collections import Counter
from dataclasses import dataclass
from fractions import Fraction


@dataclass(frozen=True)
class Fit:
    early: tuple[int, ...]
    cut: tuple[int, ...]
    crossing: int
    work: int
    cost: Fraction
    lower: Fraction

    @property
    def regret_bound(self):
        return self.cost - self.lower


def _partition(parent, cap):
    m = len(parent)
    size = [1] * m
    cut = set()
    for i in reversed(range(m)):
        if size[i] > cap:
            cut.add(i)
        elif i:
            size[parent[i]] += size[i]
    owner = []
    cells = {}
    for i, p in enumerate(parent):
        root = i if not i or i in cut or p in cut else owner[p]
        owner.append(root)
        cells.setdefault(root, []).append(i)
    return cut, owner, cells


def _sites(mask):
    while mask:
        bit = mask & -mask
        yield bit.bit_length() - 1
        mask ^= bit


def _solve(cell, counts, n, penalty):
    # Subset sums. After bit j all subsets differing only on bits 0..j
    # have contributed to the entry for their superset.
    width = 1 << len(cell)
    freq = [0] * width
    for mask, number in counts.items():
        code = sum(((mask >> i) & 1) << j for j, i in enumerate(cell))
        freq[code] += number
    for j in range(len(cell)):
        bit = 1 << j
        for a in range(bit, width, 2 * bit):
            for k in range(a, a + bit):
                freq[k] += freq[k - bit]

    best = penalty * n + 1
    extra = [best + n * len(cell)] * len(cell)
    for code in range(width):
        score = n * code.bit_count() + penalty * freq[width - 1 - code]
        if score < best:
            best, winner = score, code
        for j in _sites(code):
            extra[j] = min(extra[j], score)
    return (best, [cell[j] for j in _sites(winner)],
            [v - best for v in extra])


def fit(parent, rows, *, cap, max_work):
    """Fit named chains from nonnegative integer masks. See TREE_FIT.md."""
    if (type(parent) is not tuple or not parent
            or any(type(p) is not int or not 0 <= p < max(1, i)
                   for i, p in enumerate(parent))):
        raise ValueError("root must be 0 and parents must precede children")
    m = len(parent)
    if (type(rows) is not tuple or not rows
            or any(type(r) is not int or r < 0 or r.bit_length() > m for r in rows)):
        raise ValueError("expected complete in-range masks")
    if any(type(k) is not int or k < 1 for k in (cap, max_work)):
        raise ValueError("expected positive integer limits")

    cut, owner, cells = _partition(parent, cap)
    work = 0
    for cell in cells.values():
        c = len(cell)
        if c >= max_work.bit_length() or ((c + 1) << c) > max_work - work:
            raise ValueError("table work exceeds allowance")
        work += (c + 1) << c

    n, penalty = len(rows), 5 * m
    counts = Counter(rows)
    local = {i: {} for i in cells}
    edges = []
    lower = penalty * counts.pop(0, 0)
    for r, number in counts.items():
        roots = {owner[i] for i in _sites(r)}
        if len(roots) == 1:
            local[roots.pop()][r] = number
        else:
            edges.append((len(roots), r, number, roots))

    chosen = set()
    extra = [0] * m
    for root, cell in cells.items():
        score, selected, gaps = _solve(cell, local[root], n, penalty)
        lower += score
        chosen.update(selected)
        for i, gap in zip(cell, gaps):
            extra[i] = gap

    # Each charged edge needs a miss or one of its blocks must pay
    # for a hit. Disjoint block supports prevent double charging.
    used = set()
    for _, r, number, roots in sorted(edges):
        if used.isdisjoint(roots):
            charge = min(penalty * number, min(extra[i] for i in _sites(r)))
            if charge:
                used.update(roots)
                lower += charge

    def evaluate(selection):
        mask = sum(1 << i for i in selection)
        score = n * len(selection) + penalty * sum(not r & mask for r in rows)
        return score, len(selection), tuple(sorted(selection))

    value, _, early = min(map(evaluate, (chosen, chosen | cut, range(m), ())))
    return Fit(early, tuple(sorted(cut)), sum(e[2] for e in edges), work,
               Fraction(value, m*n), Fraction(lower, m*n))
