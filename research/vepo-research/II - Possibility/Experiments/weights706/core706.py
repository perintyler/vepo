"""Pareto optimization over pairs of source representations with a fixed input image."""

from attached_rules import TRUE
from lift_constraints import FLIP, constraints
from lift_front import ZERO, compile_plans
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


from dag705 import compile_dag,encode
class Solver:
    """One attaining pair per efficient output image. Physical multiplicities are discarded."""

    def __init__(self, model, base, final, callers, chunks):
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
        paths,groups=encode(model,chunks,prices)
        rows={r for r in rows if r.isdisjoint(paths)}
        self.root=compile_dag(frozenset(rows),prices,model,chunks,work)

def prune(items,w):
    w.charge("subsets",len(items)**2)
    ans={(m,f) for m,f in items if not any((m!=n or f!=g) and g<=f and not n&~m for n,g in items)}
    if len(ans)>512:raise OverflowError(("effects",len(ans)))
    return ans

def all_effects(root,w):
    memo={}
    def visit(node):
        if node in memo:return memo[node]
        w.charge("visit",1)
        if node.kind=='leaf':out={(0,0)}
        elif node.kind=='shift':
            out={(m|node.delta,f+node.fee[2]) for m,f in visit(node.children[0])}
        elif node.kind=='or':
            out=prune(set().union(*(visit(ch) for ch in node.children)),w)
        else:
            out={(0,0)}
            for ch in node.children:
                child=visit(ch)
                w.charge('cross',len(out)*len(child),2000000)
                out=prune({(m|n,f+g) for m,f in out for n,g in child},w)
        w.charge("kept",len(out),2000000)
        memo[node]=out
        return out
    return visit(root) if root else set()

def ids(mask):
    while mask:
        low=mask&-mask
        yield low.bit_length()-1
        mask^=low

def ask(ans,K,paid,w):
    items=set()
    for m,f in ans:
        d=frozenset(ids(m))
        w.charge('terms',len(d))
        items.add(((len({K[i][0] for i in d}-paid),sum(K[i][2] for i in d),f),d))
    w.charge("pareto",len(items)**2)
    return {(c,d) for c,d in items if not any(t!=c and all(i<=j for i,j in zip(t,c)) for t,v in items)}

