"""Solve or verify the minimum total at an already certified peak."""

from migration_check import require, verify
from migration_order import Budget, Scheduler
from order_blocks import Costs, Tables, Work, certify
from order_search import discover
from order_space import transition
from products import bits


class Proof:
    def __init__(self, supplied):
        self.records = [] if supplied is None else supplied
        require(isinstance(self.records, list))
        self.reading = supplied is not None
        self.next = 0
        self.tables = Tables()

    def segment(self, base, start, domain, threshold=None):
        if not domain:
            return 0, []
        costs = base.restrict(start, domain)
        activation = costs.old.pop(domain, 0)
        terminal = costs.new.pop(domain, 0)
        if not self.reading:
            self.records.append(discover(self.tables, costs, domain))
        require(self.next < len(self.records))
        blocks = self.records[self.next]
        self.next += 1
        value, order = certify(self.tables, costs, domain, blocks, activation, terminal, threshold)
        return value+domain.bit_count()*base.cost(start), order

    def separate(self, base, lo, hi):
        # Large cases can benefit from moving outsiders before a shared support.
        if lo.bit_count() <= 20 or not base.old:
            return 0
        core = min(base.old, key=lambda m: (-base.old[m], m)) & hi
        if not core or core & ~lo or core == hi:
            return 0
        outside = hi ^ core
        singletons = {j: base.cost(j) for j in bits(core)}
        bound = max(base.cost(i | j)-v for i in bits(outside) for j, v in singletons.items())
        self.segment(base, outside, core, bound)
        return core


def solve(paths, old, new, plan, supplied=None):
    budget = Budget()
    s = Scheduler(paths, old, new, budget)
    verify(paths, old, new, plan, budget.charge)
    peak = plan["upper"]
    require(plan["lower"] == peak)
    work = Work()
    forward = Costs(s.start, s.finish, work)
    reverse = Costs(s.finish, s.start, work)
    proof = Proof(supplied)
    best = None
    if not peak:
        best = 0, 0, []
    else:
        for last in bits(plan["core"]):
            cut = transition(s, plan, last)
            if cut is None:
                continue
            lo, hi = cut
            free = hi ^ lo
            neutral = sum(j for j in bits(free)
                          if forward.cost(j) == reverse.cost(j) == 0)
            core = proof.separate(forward, lo, hi)
            active = free ^ neutral
            work.charge("boundaries", 1 << active.bit_count(), 100_000)
            sub = active
            while True:
                x = lo | sub
                tail = s.universe ^ (last | x | neutral)
                a, left = proof.segment(forward, 0, x ^ core)
                b, middle = proof.segment(forward, x ^ core, core)
                c, right = proof.segment(reverse, 0, tail)
                # The two sides include the states immediately before and after
                # the pivot. Neutral digits can precede both at cost zero.
                order = list(bits(neutral))+left+middle+[last]+right[::-1]
                total = a+b+c
                if best is None or total <= best[0]:
                    high = pos = 0
                    for j in order:
                        pos |= j
                        high = max(high, forward.cost(pos))
                    row = total, high, order
                    best = row if best is None else min(best, row)
                if not sub:
                    break
                sub = (sub-1) & active
    require(best is not None and proof.next == len(proof.records))
    total, high, order = best
    if supplied is None and peak:
        if high != peak:
            raise ValueError("no witness reaches both bounds")
        x = 0
        values = [0]
        for j in order:
            x |= j
            values.append(forward.cost(x))
        plan = dict(plan, order=[paths[j.bit_length()-1] for j in order], misses=values)
        verify(paths, old, new, plan, budget.charge)
    require(sum(plan["misses"]) == total)
    return dict(plan=plan, total=total, blocks=proof.records, work=work, peak_work=budget)
