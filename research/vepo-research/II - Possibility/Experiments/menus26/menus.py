"""Synthesize a family of independently switchable source edits."""

from dataclasses import dataclass

from closure import ranked


@dataclass(frozen=True)
class Menu:
    low: int
    high: int
    guaranteed: int
    reward: int

    @property
    def optional(self):
        return self.high ^ self.low

    def select(self, enabled):
        """Return a full edit mask, accepting only a subset of optional bits."""
        if type(enabled) is not int or enabled < 0 or enabled & ~self.optional:
            raise ValueError("expected a subset of optional edits")
        return self.low | enabled


def menu(gains, clauses, credit, *, anchor=None, on=0, off=0, work=None):
    """Maximize minimum signed gain plus credit for each independent switch.

    A clause is a disjunction of two or three signed, distinct edit variables
    with both signs. Literal i uses bit abs(i)-1. If supplied, anchor is a
    complete edit mask that must remain selectable. The masks on and off fix
    edits throughout the family. Return None if infeasible.
    """
    gains = tuple(gains)
    n = len(gains)
    if n > 5000 or any(type(g) is not int for g in gains):
        raise ValueError("expected at most 5000 integer gains")
    if type(credit) is not int or credit < 0:
        raise ValueError("expected a nonnegative integer credit")
    if anchor is not None and (type(anchor) is not int or not 0 <= anchor < 1 << n):
        raise ValueError("invalid anchor")

    # Bits 0..n-1 specify the lower endpoint, n..2n-1 the upper.
    # A switchable edit contributes a bonus point to break primary ties.
    scale = n + 1
    bonus = credit * scale + 1
    weights = [scale * max(g, 0) - bonus for g in gains]
    weights.extend(scale * min(g, 0) + bonus for g in gains)
    rules = [(-i, i + n) for i in range(1, n + 1)]
    for row in clauses:
        c = tuple(row)
        if (len(c) not in (2, 3) or any(type(v) is not int or not 1 <= abs(v) <= n for v in c)
                or len({abs(v) for v in c}) != len(c) or not min(c) < 0 < max(c)):
            raise ValueError("expected a mixed clause on distinct edits")
        if len(rules) >= 100_000:
            raise OverflowError("menu clause limit")
        # Positive literals must hold at low and negative ones at high.
        rules.append(tuple(v if v > 0 else v - n for v in c))

    full = (1 << n) - 1
    if any(type(x) is not int or x < 0 or x > full for x in (on, off)) or on & off:
        raise ValueError("invalid fixed edit masks")
    fixed_on, fixed_off = on, off << n
    if anchor is not None:
        if on & ~anchor or off & anchor:
            return None
        fixed_on |= anchor << n
        fixed_off |= full ^ anchor
    answer = ranked(weights, rules, on=fixed_on, off=fixed_off, work=work)
    if not answer:
        return None
    score, bits = answer[0]
    low, high = bits & full, bits >> n
    reward, dimension = divmod(score, scale)
    if low & ~high or dimension != (low ^ high).bit_count():
        raise ArithmeticError("inconsistent menu result")
    return Menu(low, high, reward - credit * dimension, reward)


class _Words:
    """Deterministic acyclic languages of LF records for one path."""

    def __init__(self, limit):
        self.limit = limit
        self.nodes = []
        self.index = {}
        self.count = []
        self.cache = {}
        self.make(True, {})

    def make(self, final, edges):
        key = final, tuple(sorted(edges.items()))
        if key not in self.index:
            if len(self.nodes) >= self.limit:
                raise OverflowError("record state limit")
            self.index[key] = len(self.nodes)
            self.nodes.append(key)
            self.count.append(int(final) + sum(self.count[v] for v in edges.values()))
        return self.index[key]

    def prepend(self, rows, suffix):
        for row in reversed(rows):
            if not row or b"\n" in row[:-1] or (not row.endswith(b"\n") and suffix):
                raise ValueError("expected complete records except at end of file")
            suffix = self.make(False, {row: suffix})
        return suffix

    def union(self, a, b):
        if a == b:
            return a
        # Avoid recursion down a long common prefix. Overlapping first
        # records require union of the two suffix languages.
        stack = [(a, b)]
        while stack:
            x, y = stack[-1]
            if (x, y) in self.cache:
                stack.pop()
                continue
            p, left = self.nodes[x]
            q, right = self.nodes[y]
            merged = dict(left)
            for token, j in right:
                i = merged.get(token, j)
                if i == j:
                    merged[token] = j
                elif (i, j) in self.cache:
                    merged[token] = self.cache[i, j]
                else:
                    stack.append((i, j))
                    break
            else:
                if len(self.cache) >= self.limit:
                    raise OverflowError("record union limit")
                self.cache[x, y] = self.make(p or q, merged)
                stack.pop()
        return self.cache[a, b]


def count_snapshots(family, choice, *, limit=200_000):
    """Count distinct source maps of a Menu for an unmodified compile_family.

    This requires one independent variable per hunk or changed file.
    The empty record sequence means absence, as in Family.materialize.
    The state and union limits are per path and exclude input storage.
    """
    if type(limit) is not int or limit <= 0:
        raise ValueError("invalid language limit")
    if not 0 <= choice.low <= choice.high < 1 << len(family.gains) or choice.low & ~choice.high:
        raise ValueError("invalid endpoints")
    paths = {}
    for path, guard, rows in family.blocks:
        paths.setdefault(path, []).append((guard, rows))
    seen = set()
    answer = 1
    for blocks in paths.values():
        language = _Words(limit)
        suffix = 0
        while blocks:
            bit, new = blocks.pop()
            if bit == 0:
                suffix = language.prepend(new, suffix)
                continue
            if not blocks or not 1 <= bit <= len(family.gains) or bit in seen:
                raise ValueError("expected a fresh hunk variable")
            opposite, old = blocks.pop()
            if opposite != -bit:
                raise ValueError("unpaired alternatives")
            seen.add(bit)
            flag = 1 << (bit - 1)
            if choice.optional & flag:
                suffix = language.union(language.prepend(old, suffix),
                                        language.prepend(new, suffix))
            else:
                suffix = language.prepend(new if choice.low & flag else old, suffix)
        answer *= language.count[suffix]
    if len(seen) != len(family.gains):
        raise ValueError("missing edit blocks")
    return answer
