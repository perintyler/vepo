"""Per-receiver static notices optimized for a measured topological trace."""
from typing import NamedTuple

from ports import Ports
from progress import _bits


class Test(NamedTuple):
    job: int
    need: int
    last: int
    direct: int


class Channels:
    """Known current labels only. No stale-delivery guarantee."""
    def __init__(self, down, owners, trace):
        n = len(down)
        if len(owners) != n or sorted(trace) != list(range(n)):
            raise ValueError("bad assignment or trace")
        rank = {v: i for i, v in enumerate(trace)}
        prefix = 0
        for i in trace:
            prefix |= 1 << i
            if down[i] & ~prefix:
                raise ValueError("not a legal trace")
        self.owners = tuple(owners)
        self.masks = {}
        for i, t in enumerate(owners):
            self.masks[t] = self.masks.get(t, 0) | (1 << i)
        self.tests = {}
        self.local = []
        self.checks = [[] for _ in down]
        self.triggers = set()
        parents = Ports(down).parents
        for j, b in enumerate(owners):
            self.local.append(parents[j] & self.masks[b])
            for a, s in self.masks.items():
                direct = parents[j] & s
                if a == b or not direct:
                    continue
                need = down[j] & s
                last = 1 << max(_bits(need), key=rank.__getitem__)
                if last & direct:
                    self.triggers.add((last.bit_length()-1, b))
                self.tests.setdefault((a, b), []).append(Test(j, need, last, direct))
                self.checks[j].append((a, b))

    def message(self, channel, own, conditional=True):
        """Masks of vetoed targets. The unconditional control checks direct edges."""
        return sum(1 << j for j, need, last, direct in self.tests[channel]
                   if direct & ~own and (not conditional or last & (direct | own)))

    def labels(self, ideal, conditional=True):
        return {ch: self.message(ch, ideal & self.masks[ch[0]], conditional)
                for ch in self.tests}

    def permits(self, job, own, labels):
        return (not own >> job & 1 and not self.local[job] & ~own
                and all(not labels[ch] >> job & 1 for ch in self.checks[job]))

    def changes(self, trace, conditional=True):
        ideal = 0
        labels = self.labels(ideal, conditional)
        result = []
        for i in trace:
            ideal |= 1 << i
            for ch in labels:
                if ch[0] == self.owners[i]:
                    new = self.message(ch, ideal & self.masks[ch[0]], conditional)
                    if labels[ch] != new:
                        labels[ch] = new
                        result.append((i, ch[1]))
        return result
