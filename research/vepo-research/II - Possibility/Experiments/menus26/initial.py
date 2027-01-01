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


def menu(gains, clauses, credit, *, anchor=None, work=None):
    """Maximize minimum signed gain plus credit for each independent switch.

    A clause is a disjunction of two or three signed, distinct edit variables
    with both signs. Literal i uses bit abs(i)-1. If supplied, anchor is a
    complete edit mask that must remain selectable. Return None if infeasible.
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
    on = off = 0
    if anchor is not None:
        on = anchor << n
        off = full ^ anchor
    answer = ranked(weights, rules, on=on, off=off, work=work)
    if not answer:
        return None
    score, bits = answer[0]
    low, high = bits & full, bits >> n
    reward, dimension = divmod(score, scale)
    if low & ~high or dimension != (low ^ high).bit_count():
        raise ArithmeticError("inconsistent menu result")
    return Menu(low, high, reward - credit * dimension, reward)
