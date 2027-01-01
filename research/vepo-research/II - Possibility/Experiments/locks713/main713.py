from locks713 import *
from main711 import data
from learn702 import groups,samples,merge
from random import Random
from fractions import Fraction
def report(key,args,extended=False):
    family=EffectFamily(*args)
    f=Fail(family)
    z,root=f.blockers()
    hist=f.histogram(z,root)
    a,b=f.successes(1,2)
    ratio=[round(float(Fraction(*f.successes(i,100))),10) for i in (1,5,10,50)]
    count=z.sizes[root[0]]
    print("summary",key,len(f.variables),len(f.live),a,b,count,hist,ratio,dict(f.w),len(z.reachable(root)),dict(z.work))
    rng=Random(713)
    tests=[set(),set(f.variables)]
    for k in range(min(512,count)):
        L,_=z.select(root,k)
        assert f.check(L)
        assert all(not f.check(L-{j}) for j in L)
        if k<(10 if extended else 1):
            tests.append(L)
            if L:tests.append(L-{min(L)})
    ws,wd=Work(),Work()
    for i in range(30 if extended else 4):
        tests.append({j for j in f.variables if rng.randrange(100)<[1,5,10,25][i%4]})
    stats=Counter()
    for L in tests:
        q=Locked(L,family,args[-1])
        solver=direct(args,L)
        assert (not q.counts)==f.check(L)
        assert solver.plans.keys()==q.counts.keys()
        if sum(t.count for t in solver.plans.values())<=512:
            assert sum(q.counts.values())<=512
            assert {(c,q.select(c,j)) for c,n in q.counts.items() for j in range(n)}==solver.effects().keys()
            stats['checked']+=1
        stats['fail']+=not q.counts
        merge(ws,q.work);merge(wd,solver.work)
    print('queries',key,len(tests),dict(stats),dict(ws),dict(wd))
if __name__=='__main__':
    for name in ['double','greedy']:report(name,data(name),True)
    ks=groups()
    for p,j,V,B,T,D,x,r in samples():report((p,j),(x,B,B|T,D,ks[p]))
