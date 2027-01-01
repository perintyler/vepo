from window438 import *
from itertools import permutations,product
L=Work()
r=Random(438)
tested=0
for _ in range(40):
    ts={}
    for n in (2,3,4):
        p=list(map(bytes,product(b"ab",repeat=n)))
        a,b=[set(r.sample(p,r.randint(1,2))) for _ in range(2)]
        A,B=[Counter({s:r.randint(1,15) for s in p if r.randrange(2)}) for _ in range(2)]
        ts[n]=Param(n,a,b,A,B,L)
    rows=endpoints(ts,L)
    a,b=[product_min([[p[i] for p in row] for row in rows],L) for i in range(2)]
    ss={n:Score(t,L) for n,t in ts.items()}
    x=[s for t in ts.values() for s,q in t.bits.items() if q&t.opt]
    r.shuffle(x)
    i=r.randint(0,min(2,len(x)))
    j=min(i+6,len(x))
    groups={2,3}
    def outside(seq):return [s for s in seq if len(s) not in groups]
    def value(path):return optimize(ss,path,[],a,b,L,10000)[0]
    h=optimize(ss,x,[],a,b,L,10000)[1]
    y=window(ss,a,b,x,i,j,groups,L,h)
    assert sorted(y)==sorted(x) and outside(y)==outside(x) and y[:i]==x[:i] and y[j:]==x[j:]
    good=[value(x[:i]+list(p)+x[j:]) for p in permutations(x[i:j]) if outside(p)==outside(x[i:j])]
    tested+=len(good)
    assert value(y)==min(good)
print(tested,dict(L))
