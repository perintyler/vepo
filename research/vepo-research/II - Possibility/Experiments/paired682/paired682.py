from audit671 import *
from sample666 import signed
from lift_front import compile_plans,ZERO,FLIP
from lift_constraints import constraints
from preference_cores import simplify_units
from itertools import combinations

class Pair:
    def __init__(self,x,B,F,D,K):
        self.x,self.B,self.F,self.D,self.K=x,B,F,D,K
        self.obs=obs={i:r for i,(p,r,n) in enumerate(K)}
        self.input=labels(x,obs)
        assert valid(x,B)
        assert set(map(tuple,D.values()))<=set(map(tuple,obs.values()))
        w=self.w=Work()
        cnf,prices=constraints(x,F,D,K,w)
        fixed,res=simplify_units(sorted(B|signed(obs,self.input)),w)
        hidden=sorted(set(x)-set(map(abs,fixed)))
        assert all(holds(x,t) for t in fixed)
        start=max(prices,default=0)+1
        self.old=old={i:start+j for j,i in enumerate(hidden)}
        rows=set(cnf)
        for r in res:
            w.charge('old',len(r))
            if any(-i in r for i in r):continue
            rows.add(frozenset(-old[abs(t)] if holds(x,t) else old[abs(t)] for t in r))
        for j,i in enumerate(hidden):
            bit=old[i]
            pay=start+len(hidden)+j
            prices[i]=prices[bit]=ZERO
            prices[pay]=FLIP
            rows.update((frozenset((-i,bit,pay)),frozenset((i,-bit,pay))))
        self.plans=compile_plans(frozenset(rows),prices,w)
    def witness(self,c,k):
        chosen=self.plans[c].select(k)
        x=toggle(self.x,{i for i,t in self.old.items() if t in chosen})
        y=toggle(self.x,chosen&self.x.keys())
        self.w.charge('audit',sum(map(len,self.B))+sum(map(len,self.F))+len(x)+4*len(self.K)+4*len(self.D))
        assert valid(x,self.B) and valid(y,self.F)
        assert labels(x,self.obs)==self.input and labels(x,self.D)==labels(y,self.D)
        out=frozenset(labels(y,self.obs))
        changes=[self.K[j] for j in self.input^out]
        assert c==(len({p for p,q,n in changes}),sum(n for p,q,n in changes),sum(x[i]!=y[i] for i in x))
        return x,y,out
    def images(self):
        if sum(plan.count for plan in self.plans.values())>512:raise OverflowError('ties')
        return {c:{self.witness(c,k)[2] for k in range(plan.count)} for c,plan in self.plans.items()}
def run(a,K):
    p,j,V,B,T,D,x,r=a
    try:
        solver=Pair(x,B,B|T,D,K)
        result=solver.images()
    except OverflowError as exc:
        print('unknown',p,j,repr(exc));return
    fixed=plans(x,B|T,D,K)
    old={c:{frozenset(labels(toggle(x,z),solver.obs)) for z in masks} for c,masks in fixed.items()}
    assert all(any(all(i<=j for i,j in zip(d,c)) for d in result) for c in old)
    print("case",p,j,len(solver.old),old==result,len(old),len(result),sum(map(len,result.values())),sum(plan.count for plan in solver.plans.values()),dict(solver.w))
    if p==(16,0):
        for c,t in sorted(result.items()):
            u,y,o=solver.witness(c,0)
            print('point',j,c,len(t),sorted(i for i in u if u[i]!=x[i])[:24],sorted(i for i in y if y[i]!=u[i])[:24])
    if (p,j)==((16,0),5):
        for z in [{1030},{1031},{1032},{1030,1031},{1030,1032}]:
            other=Pair(toggle(x,z),B,B|T,D,K)
            assert other.input==solver.input
            assert other.images()==result
            print("alias",sorted(z),len(other.plans),other.w['states'])
if __name__=='__main__':
    groups={p:[(path,(r,g),n) for path,t,r,g,n in chunks] for p,chunks in records()}
    for a in samples():run(a,groups[a[0]])
