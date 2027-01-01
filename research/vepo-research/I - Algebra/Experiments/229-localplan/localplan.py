"""Compile jobs to local dispatch and point-to-point approval streams."""
from types import SimpleNamespace

from antichain import Frontier
from channels import Channels
from consider import generators, insert
from flexible import layers
from onlinevotes import compile_stream
from progress import _bits
from stuck import solve


def design(down, owners, trace):
    best = solve(down, owners, trace)
    choices = Frontier(down, owners, trace, best.price).states
    q = min(choices, key=lambda s: (len(layers(s.order, ())), s.added())).order
    extra = tuple((i, j) for i, j in generators(q) if not down[j] >> i & 1)
    return best.price, extra


class Team:
    """Single-run state. Trust authenticated messages for this plan and run."""

    def __init__(self, down, channels, owner, extra):
        own = channels.masks[owner]
        self.parents = {j: channels.local[j] for j in _bits(own)}
        self.inbox = {j: tuple(channels.checks[j]) for j in self.parents}
        self.blocks = dict(self.parents)
        for i, j in extra:
            if j in self.blocks:
                self.blocks[j] |= 1 << i
        self.initial = {ch: sum(1 << t.job for t in tests)
                        for ch, tests in channels.tests.items() if ch[1] == owner}
        self.veto = dict(self.initial)
        outgoing = {ch: tests for ch, tests in channels.tests.items() if ch[0] == owner}
        self.sender = compile_stream(down, SimpleNamespace(tests=outgoing))

    def receive(self, channel, mask):
        if channel not in self.initial or mask & ~self.initial[channel]:
            raise ValueError("invalid label")
        self.veto[channel] &= mask

    def approved(self, j):
        return (not self.sender.done >> j & 1 and not self.parents[j] & ~self.sender.done
                and all(not self.veto[ch] >> j & 1 for ch in self.inbox[j]))

    def ready(self, j):
        return self.approved(j) and not self.blocks[j] & ~self.sender.done

    def complete(self, j):
        if j not in self.blocks or not self.ready(j):
            raise ValueError("unavailable")
        return self.sender.step(j)


def network(down, owners, trace, edges=(), factory=Team):
    """Input is a valid reflexive predecessor closure. No shared live state."""
    c = Channels(down, owners, trace)
    edges = tuple(edges)
    if any(not 0 <= i < len(down) or not 0 <= j < len(down)
           or i == j or owners[i] != owners[j] for i, j in edges):
        raise ValueError("expected strict local edges")
    if insert(tuple(down), edges) is None:
        raise ValueError("cyclic dispatch")
    return {a: factory(down, c, a, edges) for a in c.masks}
