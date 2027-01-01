"""Check exact snapshot diffs, specialize all proved guards, then optimize paths."""
from collections import Counter
from functools import lru_cache

from atlas import build
from causality import CausalProgram
from crosscost import score


def workflow(plan,support,*,optimized=True):
    """Path components remain bytes. Use hex only to encode workflow identities."""
    rows = [[] for _ in range(1+max((v for u,v in plan.jobs),default=-1))]
    for (u,v),row in plan.jobs.items():
        work = 0
        for p,old,new,checks in row:
            work += 1+len(checks)
            if old is None or new is None:
                work += p.count(b'/')+1
        if optimized:
            work -= plan.capacity[u,v]
        rows[v].append([u,work,[p.hex() for p,_,_,_ in row]])
    return dict(jobs=rows,target=sorted(p.hex() for p in support))


class GuardPlan:
    """A choice of one triple and independent ranks yields an executable history."""
    def __init__(self,scripts,support,claim=None):
        self.compiled = CausalProgram(scripts)
        self.runner = self.compiled.bind(self.compiled.capacity)
        self.spec = workflow(self.compiled,support)
        self.rows,self.select = build(self.spec,claim)
        self.prices = {(u,v):cost for v,row in enumerate(self.spec['jobs']) for u,cost,_ in row}

    def execute(self,host,index,choices,order=None):
        path = (-1,*self.select(index,choices))
        result,counts = self.runner.execute(host,path,order)
        if result is not None:
            clocks,freq = {},Counter()
            span = 0
            for e in zip(path,path[1:]):
                files = [p for p,_,_,_ in self.compiled.jobs[e]]
                freq.update(files)
                end = max((clocks.get(f,0) for f in files),default=0)+self.prices[e]
                span = max(span,end)
                for f in files:
                    clocks[f] = end
            if [sum(counts.values()),span,score(freq)]!=self.rows[index]['cost']:
                raise ValueError("execution disagrees with certified cost")
        return path,result,counts


def intersection(a,b):
    """Count common winning route identities of two Regions on the same vertex IDs."""
    def prepare(r):
        if r.graph is None:
            return []
        tables = []
        for f in r.parts:
            rows = [tuple((r.origin.get(e),k) for e,k in row) for n,row in f.nodes]
            tables.append((rows,f.root))
        return tables
    def overlap(left,right):
        x,u = left
        y,v = right
        @lru_cache(None)
        def joint(i,j):
            if i==1 or j==1:
                return int(i==j)
            return sum(joint(c,d) for e,c in x[i] for f,d in y[j] if e==f)
        total = joint(u,v)
        joint.cache_clear()
        return total
    old,new = prepare(a),prepare(b)
    return sum(overlap(x,y) for x in old for y in new)
