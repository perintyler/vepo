from broadcast675 import *
from check674 import load
from preference_cores import simplify_units
def result(ix):
    assert sum(a.count for a in ix.plans.values())<=512
    return {c:{ix.mask(c,t) for t in range(plan.count)} for c,plan in ix.plans.items()}
def residual(G,R,x):
    fixed={i if x[i] else -i for i in R}|{TRUE}
    return {frozenset(t for t in r if -t not in fixed) for r in G if fixed.isdisjoint(r) and all(-t not in r for t in r)}
if __name__=='__main__':
    docs=dict(load())
    old=dict(known())
    groups={p:[(path,(r,g),n) for path,t,r,g,n in chunks] for p,chunks in records()}
    for p,j,V,B,T,D,x,r in samples():
        K=groups[p]
        w=Work()
        try:ix,R,G,trace=refine(x,B,B|T,D,K,w)
        except OverflowError as e:
            print('limit',p,j,str(e),dict(w))
            continue
        ans=result(ix)
        assert ans==plans(x,B|T,D,K)
        if (p,j) in docs:
            rr,gg,_=docs[p,j]
            assert rr==R and residual(G,R,x)==residual(gg,R,x)
        cubeset=cubes(x,G,K,D,w)
        for free,ids in cubeset:
            assert whole(x,free,G)
            assert ans==plans(toggle(x,free),B|T,D,K)
        print("case",p,j,len(R),len(G),[len(s) for s,_ in cubeset],trace,dict(w))
        print('data',json.dumps([p,j,sorted(R),sorted(G),[[sorted(s),ids] for s,ids in cubeset]]))
