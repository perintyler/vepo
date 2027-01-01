"""Retain incomparable pairs under a fixed recovery-tag budget."""

from dataclasses import dataclass


@dataclass(frozen=True)
class Frontier:
    times: tuple
    down: tuple
    best: int
    ties: int
    transitions: int
    peak: int
    exact: bool

    def at(self, pairs):
        """Inclusive predecessor masks attaining exactly pairs incomparabilities."""
        if not self.ties <= pairs <= self.best:
            raise ValueError("outside the two-chain interval")
        down = list(self.down)
        remain = self.best - pairs
        # More distant consequences under transitivity come first.
        for gap in reversed(range(1, len(down))):
            for i in range(len(down)-gap):
                if not remain:
                    return tuple(down)
                j = i + gap
                if self.times[i] < self.times[j] and not down[j] >> i & 1:
                    down[j] |= 1 << i
                    remain -= 1
        assert remain == 0
        return tuple(down)


def frontier(times, edges, budget=100_000, beam=None):
    """Job indices in nondecreasing time order. Only marked jobs supplied.
    Edges include all needed dependencies through hidden jobs.
    A finite beam may yield only a witness. Check exact before claiming a maximum.
    """
    if beam is not None and beam < 1:
        raise ValueError("beam must be positive")
    exact = True
    times = tuple(times)
    n = len(times)
    if any(a > b for a, b in zip(times, times[1:])):
        raise ValueError("unsorted times")
    if any(a == b for a, b in zip(times, times[2:])):
        raise ValueError("three simultaneous marks")
    pred = [0]*n
    for i, j in edges:
        if not 0 <= i < j < n or times[i] == times[j]:
            raise ValueError("non-strict or invalid arc")
        pred[j] |= 1 << i

    # Colors interchangeable. Only store the two outstanding suffixes.
    table = {(0, 0): (0, ())}
    count = ties = 0
    peak = 1
    for j in range(n):
        bit = 1 << j
        tied = j > 0 and times[j] == times[j-1]
        ties += tied
        after = {}
        for (a, b), (score, down) in table.items():
            for own, other in ((a, b), (b, a)):
                if tied and not own & (bit >> 1):
                    continue
                count += 1
                if count > budget:
                    raise OverflowError("transition budget")
                last = (own & pred[j]).bit_length()
                suffix = own & -(1 << last)
                key = (suffix, other | bit)
                gain = score + suffix.bit_count()
                if key not in after or after[key][0] < gain:
                    after[key] = gain, down + ((2*bit-1) ^ suffix,)
        peak = max(peak, len(after))
        if beam is not None and len(after) > beam:
            exact = False
            ranked = sorted(after, key=lambda k: after[k][0], reverse=True)
            after = {k: after[k] for k in ranked[:beam]}
        table = after
    best, down = max(table.values())
    return Frontier(times, down, best, ties, count, peak, exact)
