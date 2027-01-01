"""Deadline broadcasts and a trace-wise certificate against directed optima."""
from collections import Counter
from typing import NamedTuple

from channels import Channels


class Counts(NamedTuple):
    directed: int
    broadcast: int
    lower: int


class Deadlines(Channels):
    def message(self, channel, own, conditional=True):
        """Veto each target until every sender prerequisite has arrived."""
        return sum(1 << t.job for t in self.tests[channel] if t.need & ~own)

    def counts(self):
        """Price and lower bounds for the legal trace passed to the constructor."""
        forced = Counter(self.owners[i] for i, r in self.triggers)
        forced_jobs = {i for i, r in self.triggers}
        waves = Counter(self.owners[i] for i in forced_jobs)
        links = Counter(a for a, r in self.tests)
        notices = Counter()
        for (a, r), tests in self.tests.items():
            last = {t.last.bit_length()-1 for t in tests}
            notices[a] += len(last)
            assert last <= forced_jobs
        for a, cost in notices.items():
            assert cost <= min(waves[a]*links[a], len(self.owners)-self.masks[a].bit_count())
        return Counts(sum(notices.values()), sum(waves.values()),
                      sum(max(forced[a], links[a]) for a in links))


def replicated(n, r):
    """n paired windows, r receiver teams. Sender jobs first, then relay, gate, targets."""
    if min(n, r) < 1:
        raise ValueError("positive sizes required")
    down = [1 << i for i in range(2*n)]
    owners = [0]*(2*n)
    def add(team, *parents):
        x = 1 << len(down)
        for i in parents:
            x |= down[i]
        down.append(x)
        owners.append(team)
        return len(down)-1
    z = [add(1, n+i) for i in range(n)]
    q = add(1)
    gate = add(2, q)
    for j in range(r):
        for i in range(n):
            add(3+j, i, z[i], gate)
    return down, owners
m=b=100
n=3*m+2+b
assert (m*b)**2<=n*(3*m+b)**2
