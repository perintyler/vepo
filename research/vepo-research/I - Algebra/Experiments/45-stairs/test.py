from itertools import permutations
from collections import Counter
from random import Random
from stairs import stairs
from probe import W,prefixes,git,TIP,certify
from instance import construct

work=Counter()
def call(g,I,P,w):
    c=Counter()
    work['vertices']+=len(g)
    work['queries']+=1
    assert work['vertices']<=3000000
    result=stairs(g,I,P,w,c)
    exact=certify({v:r for v,r in g.items() if v not in P},I,w)
    assert result==exact,(g,I,P,w,result,exact,c)
    return result,c

def small():
    total=Counter()
    for ids in permutations(range(4)):
        for bits in range(64):
            it=iter((bits>>i)&1 for i in range(6))
            g={v:tuple(y for y in ids[:j] if next(it)) for j,v in enumerate(ids)}
            sinks=[x for x in g if not g[x]]
            for ps in range(1,1<<len(sinks)):
                p={x for j,x in enumerate(sinks) if ps>>j&1}
                for I in permutations(ids,2):
                    for w in [(1,1),(4,1)]:
                        result,c=call(g,I,p,w)
                        total.update(c)
    print('small',work,total,flush=True)
    rng=Random(37)
    for _ in range(5000):
        n=rng.randrange(5,21)
        ids=rng.sample(range(n),n)
        I=tuple(rng.sample(ids,2))
        g={x:tuple(y for y in ids[:i] if rng.random()<.22) for i,x in enumerate(ids)}
        p={x for x in g if not g[x] and rng.random()<.75}
        w=rng.choice(W)
        result,c=call(g,I,p,w)
        if c['discarded'] and result and not total['witness']:
            print('suffix',g,I,p,w,c,result,flush=True)
            total['witness']+=1
        total.update(c)
    print('extended',work,total,flush=True)
    assert work['queries']<=200000
    for n in [2,31,64,65,100,129]:
        for y in [1,2]:
            g,I,_,_,P,*_=construct([1]+[3]*(n-1),[y]+[3]*(n-1),2,False)
            result,c=call(g,I,set(P),(1,1))
            assert bool(result)==(y==1)
            print('ov',n,y,c,flush=True)

def real():
    raw=[r.split() for r in git('rev-list','--parents','--topo-order',TIP).decode().splitlines()]
    ids={x:i for i,x in enumerate(sorted(r[0] for r in raw))}
    print('history',TIP,len(ids),flush=True)
    for label,order in [('natural',tuple),('reverse',lambda a:tuple(reversed(a))),('sorted',lambda a:tuple(sorted(a)))]:
        g={ids[v]:order(tuple(ids[y] for y in row)) for v,*row in raw}
        for w in W:
            total=Counter()
            hist=Counter()
            for I in g.values():
                if len(I)!=2:
                    continue
                limits=[None]*3
                for cost,h,p in prefixes(g,I):
                    if p is None:
                        break
                    if len(p)<2 or sum(map(len,h.values()))>4*cost:
                        continue
                    result,c=call(h,I,p,w)
                    if not limits[-1]:
                        total.update(c)
                        total['probes']+=1
                        hist[(bool(result),c['kept'])]+=1
                    if result:
                        for i,t in enumerate([1,2,10**9]):
                            if c['kept']<=t and limits[i] is None:
                                limits[i]=cost
                    if limits[0]:
                        break
                for i,k in enumerate(limits):
                    total['cost'+str(i)]+=k or cost
            print(label,w,[total[x] for x in ['cost0','cost1','cost2','probes','bfs','reverse','suffix','sort','maxpass','propagate','requests','chain','discarded','requested','kept']],sorted(hist.items()),flush=True)
    print(work)
if __name__=='__main__':
    small()
    real()
