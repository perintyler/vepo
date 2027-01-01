"""History-dependent, trace-optimal, delay-safe approvals on add-only streams."""
from collections import defaultdict

from progress import _bits


class Batcher:
    """Rows are (channel, target, release mask, deadline mask)."""

    def __init__(self, rows):
        self.links = defaultdict(list)
        self.left = {}
        self.labels = {}
        self.ready = defaultdict(int)
        self.done = 0
        self.visits = 0
        for channel, j, c, d in rows:
            key = (channel, j)
            if c <= 0 or d <= 0 or c & ~d or j < 0 or key in self.left:
                raise ValueError("bad row")
            self.labels[channel] = self.labels.get(channel, 0) | (1 << j)
            self.left[key] = [c.bit_count(), d.bit_count()]
            for i in _bits(d):
                self.links[i].append((channel, j, c >> i & 1))

    def step(self, i):
        """Feed each local completion once. Return changed channels and veto masks."""
        if self.done >> i & 1:
            raise ValueError("duplicate completion")
        self.done |= 1 << i
        send = {}
        for ch, j, direct in self.links.get(i, ()):
            self.visits += 1
            left = self.left[ch, j]
            left[0] -= direct
            left[1] -= 1
            if direct and not left[0]:
                self.ready[ch] |= 1 << j
            if not left[1] and self.labels[ch] >> j & 1:
                send[ch] = None
        for ch in send:
            self.labels[ch] &= ~self.ready[ch]
            self.ready[ch] = 0
            send[ch] = self.labels[ch]
        return send


def compile_stream(down, channels):
    """Use the maximal sender prerequisites. Ignore the trace-specific last field."""
    def rows():
        for ch, tests in channels.tests.items():
            for t in tests:
                frontier = t.need
                for i in _bits(t.need):
                    frontier &= ~(down[i] ^ (1 << i))
                yield ch, t.job, t.direct, frontier
    return Batcher(rows())
