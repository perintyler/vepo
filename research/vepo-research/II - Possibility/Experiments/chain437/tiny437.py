from chain437 import *
from itertools import product,permutations
L=Work()
r=Random(437)
tested=0
for _ in range(30):
    ts={}
    for n in (2,3):
        p=list(map(bytes,product(b"ab",repeat=n)))
        a,b=[set(r.sample(p,r.randint(1,2))) for _ in range(2)]
        A,B=[Counter({s:r.randint(1,15) for s in p if r.randrange(2)}) for _ in range(2)]
        ts[n]=Param(n,a,b,A,B,L)
    rows=endpoints(ts,L)
    a,b=[product_min([[p[i] for p in row] for row in rows],L) for i in range(2)]
    ss={n:Score(t,L) for n,t in ts.items()}
    x=[s for t in ts.values() for s,q in t.bits.items() if q&t.opt]
    r.shuffle(x)
    if not x:continue
    for d in {len(x),max(1,len(x)//2)}:
        tail=x[-d:]
        n=len(x[-1])
        def check(t):return [s for s in t if len(s)!=n]==[s for s in tail if len(s)!=n]
        def value(path):return optimize(ss,path,[],a,b,L,10000)[0]
        _,h,x=optimize(ss,x,[],a,b,L,10000)
        y=reorder(ss,a,b,x,d,n,L,h)
        assert check(y[-d:]) and sorted(y)==sorted(x)
        good=[value(x[:-d]+list(p)) for p in permutations(tail) if check(p)]
        tested+=len(good)
        assert value(y)==min(good)
print(tested,dict(L))
