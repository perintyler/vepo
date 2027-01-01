"""One watched prerequisite per job for LOCALPLAN actors."""
from collections import defaultdict
from random import Random

from localplan import Team
from progress import _bits


class Watch(Team):
    """Local jobs use integer events. Remote approvals use channel tuples."""

    def __init__(self, down, channels, owner, extra, *, rng=None):
        super().__init__(down, channels, owner, extra)
        rng = Random() if rng is None else rng
        self.watching = defaultdict(int)
        self.todo = {}
        self.enabled = set()
        self.wakes = self.inspected = self.incidences = 0
        for j, bits in self.blocks.items():
            events = list(_bits(bits)) + list(self.inbox[j])
            self.incidences += len(events)
            rng.shuffle(events)
            self.todo[j] = events
            self._arm(j)

    def _arm(self, j):
        events = self.todo[j]
        while events:
            e = events.pop()
            self.inspected += 1
            if isinstance(e, int):
                pending = not self.sender.done >> e & 1
            else:
                pending = self.veto[e] >> j & 1
            if pending:
                self.watching[e] |= 1 << j
                return
        self.enabled.add(j)

    def _wake(self, event, still):
        wake = self.watching[event] & ~still
        self.watching[event] &= still
        for j in _bits(wake):
            self.wakes += 1
            self._arm(j)

    def receive(self, channel, mask):
        super().receive(channel, mask)
        self._wake(channel, self.veto[channel])

    def ready(self, j):
        return j in self.enabled

    def complete(self, j):
        out = super().complete(j)
        self.enabled.remove(j)
        self._wake(j, 0)
        return out
