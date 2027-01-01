"""Pareto optimization over pairs of source representations with a fixed input image."""

from attached_rules import TRUE
from lift_constraints import FLIP, constraints
from lift_front import ZERO
from compile704 import compile_plans, price, beats
from migration_check import require
from order_blocks import Work
from preference_cores import simplify_units
from repair_rules import holds, labels, toggle, valid


def signed(observations, active):
    rows = set()
    for j, q in observations.items():
        if j in active:
            rows.update((t,) for t in q)
        else:
            rows.add(tuple(-t for t in q))
    return {tuple(t for t in r if t != -TRUE) for r in rows if TRUE not in r}


class Archive:
    """One attaining pair per efficient output image. Physical multiplicities are discarded."""

    def __init__(self, model, base, final, callers, chunks, reserved, unpaid):
        self.reserved,self.unpaid=reserved,unpaid
        self.work = work = Work()
        self.model = model.copy()
        self.observations = obs = {j: tuple(q) for j, (_, q, _) in enumerate(chunks)}
        require(set(map(tuple, callers.values())) <= set(obs.values()))
        self.base, self.final = set(base), set(final)
        require(valid(model, self.base))
        self.callers, self.chunks = callers, chunks
        self.active = labels(model, obs)
        cnf, prices = constraints(model, self.final, callers, chunks, work)
        conditions = self.base | signed(obs, self.active)
        fixed, residual = simplify_units(sorted(conditions), work)
        require(all(holds(model, t) for t in fixed))
        # Use flip coordinates relative to model on both sides. Only old
        # coordinates not determined by propagation need a private copy.
        hidden = sorted(model.keys() - set(map(abs, fixed)))
        start = max(prices, default=0) + 1
        self.old = old = {i: start+j for j, i in enumerate(hidden)}
        rows = set(cnf)
        for r in residual:
            work.charge("old", len(r), 2000000)
            if not any(-t in r for t in r):
                rows.add(frozenset(-old[abs(t)] if holds(model, t) else old[abs(t)] for t in r))
        for i, bit in old.items():
            # A mismatch forces a positive flag. A gratuitous flag cannot be efficient.
            pay = bit + len(old)
            prices[i] = prices[bit] = ZERO
            prices[pay] = FLIP
            rows.add(frozenset((-i, bit, pay)))
            rows.add(frozenset((i, -bit, pay)))
        for i in reserved:
            if i in old:
                prices[old[i]+len(old)]=ZERO
            else:
                prices[i]=ZERO
        paths=sorted({p for p,q,n in chunks if set(q)-{TRUE} and -TRUE not in q and not any(-t in q for t in q)})
        assert len(paths)==sum(c==(1,0,0) for c in prices.values())
        for i,path in enumerate(paths,max(model)+1):
            assert prices[i]==(1,0,0)
        bits={p:1<<i for i,p in enumerate(sorted(unpaid))}
        self.bits=bits
        indices={j:bits[p] for j,p in enumerate(paths,max(model)+1) if p in bits}
        prices={i:(*c,0) for i,c in prices.items()}
        # Move optional charges to corresponding byte indicators.
        for r in list(rows):
            if len(r)!=2 or max(r) not in indices:continue
            path=max(r)
            j=-min(r)
            assert prices[j][1]>0
            prices[j]=(*prices[j][:3],indices[path])
            rows.remove(r)
        self.plans = compile_plans(frozenset(rows), prices, work)

    def witness(self, cost, rank=0):
        chosen = self.plans[cost].select(rank)
        x = toggle(self.model, {i for i, bit in self.old.items() if bit in chosen})
        y = toggle(self.model, chosen & self.model.keys())
        self.work.charge("audit", sum(map(len, self.base)) + sum(map(len, self.final))
                         + len(x) + 4*len(self.chunks) + 4*len(self.callers))
        require(valid(x, self.base) and valid(y, self.final))
        require(labels(x, self.observations) == self.active)
        require(labels(x, self.callers) == labels(y, self.callers))
        delta = frozenset(labels(y, self.observations) ^ self.active)
        require(cost == (len({self.chunks[j][0] for j in delta}-self.unpaid),
                         sum(self.chunks[j][2] for j in delta), sum(x[i] != y[i] for i in x if i not in self.reserved),
                         sum(self.bits[p] for p in {self.chunks[j][0] for j in delta}&self.unpaid)))
        return delta, x, y

    def effects(self):
        if sum(plan.count for plan in self.plans.values()) > 512:
            raise OverflowError("image ties")
        answers = {}
        for cost, plan in sorted(self.plans.items()):
            for rank in range(plan.count):
                delta, x, y = self.witness(cost, rank)
                answers.setdefault((cost, delta), (x, y))
        return answers
def evaluate(effects,x,work):
    prices={(price(c,x),d) for c,d in effects}
    work.charge('query',len(prices)**2)
    return {(c,d) for c,d in prices if not any(beats(t,c) for t,z in prices)}

