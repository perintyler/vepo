from family684 import *
from nav661 import components
from functools import cache
class Task:
    def __init__(self,a,U):
        self.a=a
        self.U=set(U)
        self.goal={(c,frozenset(t^a.input)) for c,group in a.images().items() for t in group}
        self.seed=set().union(*(t for c,t in self.goal))
        assert self.seed<=self.U
        self.w=Work()
        self.u,self.edits=canonical(a)
    def test(self,S):
        a,w=self.a,self.w
        bad=set()
        def learn(z):
            w.charge('labels',len(a.K)*2)
            cut=frozenset((labels(z,a.obs)^a.input)&self.U-S)
            assert cut
            bad.add(cut)
        def solve(x,F,D,K):
            w.charge("calls",1,512)
            ix=LiftFront(x,F,D,K)
            for key,n in ix.work.items():w.charge(key,n,{'states':200000,'terms':200000,'cells':2000000}.get(key,40000000))
            return ix
        selected={i:a.obs[i] for i in S}
        before=a.B|signed(selected,a.input)
        for c,m in self.edits:
            y=toggle(self.u,m)
            ix=solve(y,before,{},[])
            d,=ix.plans
            if d[2]<c[2]:
                for j in range(min(ix.plans[d].count,12)):
                    u=toggle(y,ix.mask(d,j))
                    assert valid(u,before)
                    learn(u)
        ix=solve(self.u,a.F,{i:q for i,q in a.D.items() if i in S},[a.K[i] for i in sorted(S)])
        many=sum(z.count for z in ix.plans.values())>512
        if len(ix.plans)>16:raise OverflowError('prices')
        for c,plan in sorted(ix.plans.items()):
            for j in sorted({int(t*(plan.count-1)//31) for t in range(32)} if many else range(plan.count)):
                y=toggle(self.u,ix.mask(c,j))
                tag=(c,frozenset(labels(y,selected)^(a.input&S)))
                if tag not in self.goal:learn(y)
        if many and not bad:raise OverflowError('unverified ties')
        return bad
def minimal(C,w):
    keep=[]
    for r in sorted(set(C),key=lambda r:(len(r),sorted(r))):
        w.charge("subsets",len(keep))
        if not any(q<=r for q in keep):keep.append(r)
    return frozenset(keep)
def optimize(t,verbose=False):
    w=Work()
    @cache
    def hit(C):
        w.charge('states',1,200000)
        w.charge('cells',sum(map(len,C)),2000000)
        if not C:return frozenset()
        parts=list(components(C))
        if len(parts)>1:return frozenset().union(*(hit(frozenset(G)) for _,G in parts))
        freq=Counter(i for r in C for i in r)
        edge=min(C,key=lambda r:(len(r),sorted(r)))
        best=None
        for i in sorted(edge,key=lambda v:(-freq[v],v)):
            w.charge("branches",1,1000000)
            option=hit(frozenset(r for r in C if i not in r))|{i}
            if best is None or len(option)<len(best):best=option
        return best
    C=frozenset()
    while True:
        S=t.seed|hit(C)
        failures=t.test(S)
        if verbose:print("step",len(S),len(C),sorted(map(len,failures))[:16],dict(t.w))
        if not failures:return S,C,w
        C=minimal(C|failures,w)
def task():
    a,cube=source()
    free={i for i,j in cube.readers}
    return Task(a,{i for i,q in a.obs.items() if not truth(a.x,free,q)})
if __name__=='__main__':
    t=task()
    print('setup',len(t.U),len(t.seed),sorted(t.seed))
    S,C,w=optimize(t,True)
    print('optimal',len(S),sorted(S),len(C),dict(w))
    print('cuts',sorted(map(sorted,C)))
