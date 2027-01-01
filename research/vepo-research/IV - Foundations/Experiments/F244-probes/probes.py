"""Audit ordered first-hit experiments on independent copies of one hidden state."""

from dataclasses import dataclass
from functools import lru_cache
from itertools import combinations
from math import comb


@dataclass(frozen=True)
class Evidence:
    hits: frozenset[int]
    unknown: tuple[int, ...]
    completions: int
    inspections: int


@dataclass(frozen=True)
class Trial:
    zeros: tuple[int, ...]
    batches: tuple
    copies: int
    inspections: int


def _indices(n, row):
    if (type(row) is not tuple or len(row) > n
            or any(type(i) is not int or not 0 <= i < n for i in row)
            or len(set(row)) != len(row)):
        raise ValueError("expected a tuple of distinct in-range positions")


def _blockers(n, rows, changed, limit):
    """Smallest cover of affected rows by items before their first change."""
    masks = [0] * n
    target = 0
    for bit, row in enumerate(rows):
        for j, x in enumerate(row):
            if x in changed:
                if j == 0:
                    return None
                target |= 1 << bit
                for y in row[:j]:
                    masks[y] |= 1 << bit
                break
    best = {0: ()}
    for i, mask in enumerate(masks):
        if mask:
            for old, chosen in tuple(best.items()):
                new = old | mask
                if len(chosen) < limit and (new not in best or len(best[new]) > len(chosen) + 1):
                    best[new] = chosen + (i,)
    return best.get(target)


@lru_cache(maxsize=128)
def _preferences(width, strength):
    """Greedily cover all bit preferences on any strength coordinates."""
    masks = [sum(1 << i for i in c) for c in combinations(range(width), strength)]
    covers = [{(m, x & m) for m in masks} for x in range(1 << width)]
    pending = set().union(*covers)
    chosen = []
    while pending:
        x = max(range(len(covers)), key=lambda i: len(pending & covers[i]))
        chosen.append(x)
        pending -= covers[x]
    return tuple(chosen)


def _orders(items, remaining):
    width = (len(items) - 1).bit_length()
    strength = min(width, remaining - 1)
    return tuple(tuple(items[i] for i in sorted(range(len(items)), key=lambda j: j ^ x))
                 for x in _preferences(width, strength))


@dataclass(frozen=True)
class Study:
    n: int
    low: int
    high: int

    def __post_init__(self):
        if not (all(type(i) is int for i in (self.n, self.low, self.high))
                and 1 <= self.n <= 256 and 0 <= self.low <= self.high <= self.n):
            raise ValueError("require 1..256 positions and valid integer cardinality bounds")

    def _validate(self, rows):
        if type(rows) is not tuple:
            raise ValueError("expected a tuple of ordered tests")
        for row in rows:
            _indices(self.n, row)

    def interpret(self, rows, answers):
        """Check a transcript. None certifies no hit anywhere in that row."""
        self._validate(rows)
        if type(answers) is not tuple or len(answers) != len(rows):
            raise ValueError("one answer per test required")
        hits, clear = set(), set()
        work = 0
        for row, x in zip(rows, answers):
            if x is None:
                clear.update(row)
                work += len(row)
            else:
                if type(x) is not int or x not in row:
                    raise ValueError("hit outside test")
                hits.add(x)
                prefix = row[:row.index(x)]
                clear.update(prefix)
                work += 1 + len(prefix)
        free = tuple(i for i in range(self.n) if i not in hits and i not in clear)
        lo = max(0, self.low - len(hits))
        hi = min(len(free), self.high - len(hits))
        if hits & clear or lo > hi:
            raise ValueError("inconsistent transcript or prior")
        return Evidence(frozenset(hits), free, sum(comb(len(free), k) for k in range(lo, hi+1)), work)

    def collision(self, rows):
        """Two distinct inputs with the same answers, or None for full identification."""
        self._validate(rows)
        if self.low == self.n or self.high == 0:
            return None
        width = 2 if self.low == self.high else 1
        if len(rows) > 16 or comb(self.n, width) * self.n * (1 << len(rows)) > 8_000_000:
            raise ValueError("fixed design exceeds cover search budget")
        for changed in combinations(range(self.n), width):
            found = _blockers(self.n, rows, changed, self.high - 1)
            if found is not None:
                base = set(found)
                fill = sorted(set(range(self.n)) - base - set(changed))
                base.update(fill[:self.high - 1 - len(base)])
                return (tuple(sorted(base | {changed[0]})),
                        tuple(sorted(base | set(changed[1:]))))
        return None

    def simulate(self, zeros, blocks=0):
        """Peel opposite ends, or screen blocks then cover the remaining positions."""
        _indices(self.n, zeros)
        if not self.low <= len(zeros) <= self.high:
            raise ValueError("input violates prior")
        if type(blocks) is not int or not 0 <= blocks <= self.n:
            raise ValueError("invalid block count")
        hidden = set(zeros)
        batches = []
        state = self.interpret((), ())
        rows = answers = ()
        while state.completions > 1:
            items = state.unknown
            remaining = self.high - len(state.hits)
            if blocks and not batches:
                batch = tuple(items[i::blocks] for i in range(blocks))
            elif blocks:
                batch = _orders(items, remaining)
            else:
                batch = (items,) if remaining == 1 else (items, items[::-1])
            reply = tuple(next((i for i in row if i in hidden), None) for row in batch)
            batches.append((batch, reply))
            rows += batch
            answers += reply
            state = self.interpret(rows, answers)
        return Trial(zeros, tuple(batches), len(rows), state.inspections)

    def worst(self, blocks=0):
        """Separate witnesses maximizing inspections, copies and rounds, in that order."""
        count = sum(comb(self.n, k) for k in range(self.low, self.high + 1))
        if count * self.n ** 2 > 10_000_000:
            raise ValueError("exhaustive simulation exceeds budget")
        winners = [None] * 3
        scores = [-1] * 3
        for k in range(self.low, self.high + 1):
            for zeros in combinations(range(self.n), k):
                trial = self.simulate(zeros, blocks)
                for j, cost in enumerate((trial.inspections, trial.copies, len(trial.batches))):
                    if cost > scores[j]:
                        scores[j], winners[j] = cost, trial
        return tuple(winners)
