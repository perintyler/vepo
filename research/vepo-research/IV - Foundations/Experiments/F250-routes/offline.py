from itertools import permutations, combinations
from collections import Counter
from pathlib import Path
from random import Random
import reordering,os
assert Path(reordering.__file__).parent==Path(os.environ["PYTHONPATH"])
rng=Random(250)
total=0

def charge(n):
    global total
    assert total+n<=750000
    total+=n

def check(m,h,trials):
    alphabet=tuple('abcdefghi'[:m+h])
    chain=alphabet[m:]
    rules=[]
    for x,y in combinations(alphabet[:m],2):
        for g in range(h+1):
            for a in (0,1):
                for b in (0,1):
                    if g==0 and a==b==0 or g==h and a==b==1:continue
                    yes=tuple(z for z,i in [(x,a),(y,b)] if i)
                    no=tuple(z for z,i in [(x,a),(y,b)] if not i)
                    rules.append((yes+chain[max(g-1,0):g],no+chain[g:g+1]))
    candidates=[w for w in permutations(alphabet) if tuple(x for x in w if x in chain)==chain]
    def ok(w,present,absent):
        return max(map(w.index,present),default=-1)>min(map(w.index,absent),default=len(w))
    ban={w:sum(1<<i for i,(p,a) in enumerate(rules) if not ok(w,p,a)) for w in candidates}
    stats=Counter()
    if trials:
        cases=[]
        for _ in range(trials):
            pivot=rng.choice(candidates)
            possible=[j for j in range(len(rules)) if not ban[pivot]>>j&1]
            cases.append(sum(1<<j for j in rng.sample(possible,rng.randint(1,min(12,len(possible))))))
    else:
        cases=range(1<<len(rules))
    def swap(w,i):return w[:i]+(w[i+1],w[i])+w[i+2:]
    for r in cases:
        charge(len(candidates))
        model=reordering.Schedule(alphabet,chain,tuple(v for i,v in enumerate(rules) if r>>i&1))
        safe=[w for w in candidates if not ban[w]&r]
        universe=set(safe)
        for target in (rng.sample(safe,min(2,len(safe))) if trials else safe):
            dist={target:0}
            todo=[target]
            for w in todo:
                for i in range(len(w)-1):
                    nxt=swap(w,i)
                    if nxt in universe and nxt not in dist:
                        dist[nxt]=dist[w]+1
                        todo.append(nxt)
            for start in (rng.sample(safe,min(36,len(safe))) if trials else safe):
                charge(1)
                best=model.plan(start,target,shortest=True)
                greedy=model.plan(start,target)
                for reply in (best,greedy):
                    assert reply.connected==(start in dist)
                    assert model.verify(start,target,reply)
                    w=start
                    for i in reply.swaps:
                        w=swap(w,i)
                        assert w in universe
                    assert (w==target)==reply.connected
                if start in dist:
                    assert len(best.swaps)==dist[start]<=len(greedy.swaps)
                    stats['extra' if len(best.swaps)<len(greedy.swaps) else 'optimal']+=1
                else:stats['blocked']+=1
    print(m,h,len(cases),sorted(stats.items()))
for args in ((2,2,0),(3,1,60),(3,2,60),(4,2,60),(4,3,50),(5,2,20)):
    check(*args)
print(total)
