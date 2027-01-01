"""Offline decisions for conditionally independent, equally accurate binary forecasts."""

from __future__ import annotations

from dataclasses import dataclass, field
from fractions import Fraction


@dataclass(frozen=True, slots=True, eq=False)
class Decision:
    """Remaining expected cost, selected action, and successors by count of yes votes."""

    cost: Fraction
    action: str
    _children: tuple[Decision, ...] = field(default=(), repr=False)

    @property
    def width(self) -> int:
        return max(0, len(self._children) - 1)

    def after(self, yes: int) -> Decision:
        """Advance by one complete batch. A yes predicts a correction."""
        if not self._children:
            raise ValueError("already at a terminal decision")
        if type(yes) is not int or not 0 <= yes <= self.width:
            raise ValueError("invalid count of yes votes")
        return self._children[yes]


def leading_losses(prefix: int, delay: int, suffix: int, files: int) -> tuple[Fraction, Fraction]:
    """False move and missed move costs in the two-layout leading model."""
    if any(type(v) is not int or v <= 0 for v in (prefix, delay, suffix, files)) or files > 3:
        raise ValueError("expected three positive lengths and 1 to 3 revisited files")
    n = prefix + delay + suffix
    g = (2, 4, 5)[files - 1]
    penalty = Fraction(n * min(delay, n - delay), 3) if files < 3 else Fraction(0)
    moved = g * prefix * delay + penalty
    stay = g * suffix * delay
    return moved + stay, max(Fraction(0), stay - moved)


def _exact(x: int | Fraction) -> Fraction:
    if type(x) not in (int, Fraction):
        raise TypeError("use int or Fraction for probabilities and costs")
    return Fraction(x)


def forecast(
    prior: Fraction,
    accuracy: Fraction,
    false_move: Fraction | int,
    missed_move: Fraction | int,
    *,
    batches: int,
    width: int,
    worker: Fraction | int = 1,
    setup: Fraction | int = 0,
) -> Decision:
    """Minimize expected charges and mistake losses. Stop on ties, then prefer smaller batches."""
    p, q, fp, fn, unit, fee = map(_exact, (prior, accuracy, false_move, missed_move, worker, setup))
    if not 0 <= p <= 1 or not Fraction(1, 2) < q < 1:
        raise ValueError("invalid prior or accuracy")
    if min(fp, fn, unit, fee) < 0:
        raise ValueError("costs must be nonnegative")
    if any(type(x) is not int or x < 0 for x in (batches, width)):
        raise ValueError("expected nonnegative integer limits")
    radius = batches * width
    if radius > 512:
        raise ValueError("offline limit of 512 votes per path")

    # Each layer uses the same posterior table, indexed by yes minus no.
    stop = {}
    yes = {}
    ratio = q / (1 - q)
    for z in range(-radius, radius + 1):
        weight = p * ratio**z
        posterior = weight / (weight + (1 - p))
        yes[z] = q * posterior + (1 - q) * (1 - posterior)
        stay, move = posterior * fn, (1 - posterior) * fp
        stop[z] = Decision(min(stay, move), "stay" if stay <= move else "move")

    if not radius:
        return stop[0]
    layer = stop
    for used in reversed(range(batches)):
        bound = used * width
        states = range(-bound, bound + 1)
        values = {z: node.cost for z, node in layer.items()}
        best = {z: (stop[z].cost, 0) for z in states}
        for k in range(1, width + 1):
            # One more committed vote before the next opportunity to decide.
            reach = bound + width - k
            values = {
                z: yes[z] * values[z + 1] + (1 - yes[z]) * values[z - 1]
                for z in range(-reach, reach + 1)
            }
            for z in states:
                best[z] = min(best[z], (values[z] + fee + k * unit, k))
        previous = {}
        for z, (cost, k) in best.items():
            if k:
                children = tuple(layer[j] for j in range(z - k, z + k + 1, 2))
                previous[z] = Decision(cost, "ask", children)
            else:
                previous[z] = stop[z]
        layer = previous
    return layer[0]
