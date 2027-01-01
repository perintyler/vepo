from itertools import product,combinations
from collections import Counter
from game import Audit
C=Counter()
def change(s,i,v):
    return s[:i]+(v,)+s[i+1:]
def run(ranks,d,b):
    n=len(ranks)
    universe=sorted(product((True,False,None),repeat=n),key=lambda x:x.count(None))
    forced=set()
    for s in universe:
        possible={next((r for x,r in zip(s,ranks) if x is False or (x is None and flag)),None) for flag in (False,True)}
        if len(possible)==1:forced.add(s)
    viable=forced
    checks=0
    for turn in range(len(universe)+1):
        value={}
        for s in universe:
            if s in viable:value[s]=0
            else:
                value[s]=min((1+max(value[change(s,i,True)],value[change(s,i,False)])
                              for i,x in enumerate(s) if x is None),default=n+1)
        nextset=set()
        for s in viable:
            safe=True
            known=[i for i,v in enumerate(s) if v is not None]
            for k in range(min(d,len(known))+1):
                for js in combinations(known,k):
                    u=list(s)
                    for j in js:u[j]=None
                    checks+=1
                    if value[tuple(u)]>b:safe=False;break
                if not safe:break
            if safe:nextset.add(s)
        if nextset==viable:break
        viable=nextset
    else:assert False
    assert checks<=5000000
    C.update(transitions=checks,params=1,states=len(value),safe=len(viable),rounds=turn+1)
    for s,v in value.items():
        a=Audit(ranks,d,b,s)
        assert v==a.needed(),(ranks,d,b,s,v,a.needed())
        assert a.repair(lambda i: True)==next((r for x,r in zip(s,ranks) if x is False),None)
        assert a.work['queries']==v
for n in range(1,6):
    for mask in range(1<<(n-1)):
        ranks=[(mask%(1<<i)).bit_count() for i in range(n)]
        for d in range(1,n+1):
            for b in range(d,n+1):run(ranks,d,b)
    print(n,C)
for n in (6,7):
    for ranks in (list(range(n)),[0]*n,[i//2 for i in range(n)]):
        for d,b in [(1,2),(2,2),(2,3),(3,5)]:run(ranks,d,b)
    print(n,C)
