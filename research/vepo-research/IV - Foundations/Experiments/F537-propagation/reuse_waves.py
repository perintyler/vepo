"""Exact certificates for two-sided changes on a dependency order."""

from collections import deque
from dataclasses import dataclass
from fractions import Fraction


def _bits(mask):
    while mask:
        bit = mask & -mask
        yield bit.bit_length() - 1
        mask ^= bit


def _union(rows, mask):
    result = 0
    for i in _bits(mask):
        result |= rows[i]
    return result


def _order(down):
    if type(down) is not tuple or not down:
        raise ValueError("expected a nonempty tuple of principal ideals")
    up = [0] * len(down)
    for i, row in enumerate(down):
        if (type(row) is not int or row < 0 or row >> len(down)
                or not row & (1 << i)):
            raise ValueError("invalid reflexive mask")
    for i, row in enumerate(down):
        for j in _bits(row):
            if down[j] & ~row or (j != i and down[j] == row):
                raise ValueError("expected a transitive antisymmetric order")
            up[j] |= 1 << i
    return up


def _width(rows):
    """Dilworth via augmenting paths in the strict comparison graph."""
    matched = {}
    incoming = {}
    for root in range(len(rows)):
        queue = deque([root])
        parent = {}
        while queue:
            left = queue.popleft()
            for right in _bits(rows[left] & ~(1 << left)):
                if right in parent:
                    continue
                parent[right] = left
                if right in matched:
                    queue.append(matched[right])
                    continue
                # Flip the path from the free right vertex to root.
                while True:
                    left = parent[right]
                    matched[right] = left
                    if left == root:
                        break
                    right = incoming[left]
                queue.clear()
                break
        incoming = {left: right for right, left in matched.items()}
    return len(rows) - len(matched)


@dataclass(frozen=True)
class Schedule:
    down: tuple[int, ...]
    rounds: int
    labels: tuple[int, ...]
    sequential: int
    reads: int

    @property
    def meets_bound(self):
        return self.reads <= self.sequential + len(self.down) // (2*self.rounds - 1)


def _measure(down, rounds, labels, baseline):
    if (type(rounds) is not int or rounds < 1 or type(labels) is not tuple
            or len(labels) != len(down)
            or any(type(x) is not int or not 0 <= x < 2*rounds - 1 for x in labels)):
        raise ValueError("invalid round or layer")
    strict = []
    for i, row in enumerate(down):
        if any(labels[j] > labels[i] for j in _bits(row)):
            raise ValueError("layers must respect dependencies")
        strict.append(sum(1 << j for j in _bits(row) if labels[j] < labels[i]))
    return Schedule(down, rounds, labels, baseline, len(down) + _width(strict))


def plan(down, rounds, *, attempts=64):
    """Try at most attempts layerings. Always return the measured schedule cost."""
    _order(down)
    if any(type(n) is not int or n < 1 for n in (rounds, attempts)):
        raise ValueError("positive integer limits required")
    order = sorted(range(len(down)), key=lambda i: down[i].bit_count())
    baseline = len(down) + _width(down)
    count = [0] * len(down)
    best = None
    for _ in range(attempts):
        start, end, previous = {}, {}, {}
        for i in order:
            pred = _bits(down[i] ^ (1 << i))
            j = previous[i] = max(pred, key=end.get, default=None)
            start[i] = end.get(j, 0)
            end[i] = start[i] + Fraction(1, 1 + count[i])
        tip = max(order, key=end.get)
        labels = tuple((2*rounds - 1)*start[i] // end[tip] for i in range(len(down)))
        candidate = _measure(down, rounds, labels, baseline)
        if best is None or candidate.reads < best.reads:
            best = candidate
        if best.meets_bound:
            break
        while tip is not None:
            count[tip] += 1
            tip = previous[tip]
    return best


@dataclass(frozen=True)
class Result:
    batches: int
    reads: int
    witness: tuple[int, int] | None
    unchanged_a: int
    unchanged_b: int


def inspect(down, schedule, probe, *, budget):
    """Probe immutable sites ('A', i) or ('B', j). A one means changed."""
    up = _order(down)
    if (type(schedule) is not Schedule or schedule.down != down
            or type(schedule.reads) is not int or type(schedule.sequential) is not int
            or schedule != _measure(down, schedule.rounds, schedule.labels,
                                     len(down) + _width(down))):
        raise ValueError("stale or invalid schedule")
    if type(budget) is not int or budget < schedule.reads:
        raise ValueError("insufficient read budget")
    middle = schedule.rounds - 1
    layers = {}
    for i, label in enumerate(schedule.labels):
        layers[label] = layers.get(label, 0) | (1 << i)

    live = (1 << len(down)) - 1
    pending_a = pending_b = batches = reads = 0
    seen = {"A": 0, "B": 0}
    marks = {"A": 0, "B": 0}

    def result(witness):
        return Result(batches, reads, witness, seen["A"] ^ marks["A"],
                      seen["B"] ^ marks["B"])

    # Always visit the middle, even if only pending checks remain.
    for distance in sorted({abs(k - middle) for k in layers} | {0}, reverse=True):
        high = live & layers.get(middle + distance, 0)
        low = live & layers.get(middle - distance, 0)
        batch = tuple((side, i) for side, mask in
                      (("A", high | pending_a), ("B", low | pending_b))
                      for i in _bits(mask))
        if not batch:
            continue
        reads += len(batch)
        batches += 1
        if reads > schedule.reads or batches > schedule.rounds:
            raise RuntimeError("schedule overrun")
        answers = probe(batch)
        if (type(answers) is not tuple or len(answers) != len(batch)
                or any(type(bit) is not bool for bit in answers)):
            raise ValueError("expected one boolean per requested site")
        for (side, i), bit in zip(batch, answers):
            seen[side] |= 1 << i
            if bit:
                marks[side] |= 1 << i
        for i in _bits(marks["A"]):
            conflict = down[i] & marks["B"]
            if conflict:
                return result((i, next(_bits(conflict))))
        lower = live & _union(down, high & marks["A"])
        upper = live & _union(up, low & marks["B"])
        pending_a = upper & ~seen["A"]
        pending_b = lower & ~seen["B"]
        live &= ~(lower | upper | low | high)

    out = result(None)
    if any(row & ~out.unchanged_b for i, row in enumerate(down)
           if not out.unchanged_a & (1 << i)):
        raise RuntimeError("incomplete equality cover")
    return out
