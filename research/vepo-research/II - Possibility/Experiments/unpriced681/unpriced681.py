from direct679 import *
from maximal678 import obligations,dominates
class Meter(Work):
    def charge(self,k,n,cap=12000000):super().charge(k,n,min(12000000,cap))
def setup():
    a,b=anchor()
    P=predicates(a,b,*cached(),Meter())[0]
    w=Meter()
    fixed,left=derive(a,b,P,w)
    assert len(left)==8 and all(len(r)==1 for r in left)
    unresolved=sorted(abs(r[0]) for r in left)
    return a,b,fixed,unresolved
def price(a,m,F):
    paths=set()
    amount=0
    for path,q,n in a.K:
        if m.isdisjoint(scope(q)):continue
        for t in (q,toggled(q,m)):
            if set(t)<=F:
                paths.add(path)
                amount+=n
            else:assert any(-i in F for i in t)
    return len(paths),amount,len(m)
def checks(a,fixed,Q,w):
    free=sorted(set(Q))
    masks=[next(iter(a.reference[c])) for c in sorted(a.reference)]
    for sample in product([0,1],repeat=len(free)):
        v=frozenset(i for i,k in zip(free,sample) if k)
        F=fixed|{i if a.x[i]!=(i in v) else -i for i in free}
        assert not any(-i in F for i in F)
        w.charge("cost",len(masks)*len(a.K))
        costs=[price(a,m,F) for m in masks]
        if any(dominates(c,d) for c in costs for d in costs):continue
        yield v,F,costs,masks

def test():
    a,b,fixed,Q=setup()
    w=Meter()
    C,W=build(a,b)
    for v,F,costs,masks in checks(a,fixed,Q,w):
        state=close(F,sorted(C),W,w)
        if not state:print('contradiction',sorted(v));continue
        units,residual=state
        H=set(map(frozenset,residual))
        def proved(r):
            w.charge("tests",len(r))
            return not units.isdisjoint(r) or any(-i in r for i in r) or frozenset(i for i in r if -i not in units) in H
        found=[]
        for i in sorted(v):
            z=masks[1]^{i}
            todo=[r for r in obligations(a,z) if not proved(r)]
            U=price(a,z,units)
            if not todo and not any(dominates(c,U) for c in costs) and z not in masks:found.append((i,U))
            else:print('attempt',i,len(todo),U,sorted(todo)[:2])
        x=toggle(a.x,v)
        ref=plans(x,a.F,a.D,a.K) if valid(x,b) else {}
        print('survived',sorted(v),costs[1],found,len(ref),len(set().union(*ref.values())-set(masks)))
    print('work',dict(w))
if __name__=='__main__':test()
