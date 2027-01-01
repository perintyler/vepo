from sparse431 import *
from itertools import product,combinations
L=Work()
r=Random(431)
cases=0
for _ in range(30):
    ts={}
    for n in [2,3,4]:
        words=list(map(bytes,product(b"ab",repeat=n)))
        a,b=[set(r.sample(words,r.randint(1,2))) for _ in range(2)]
        A,B=[Counter({s:r.randint(1,25) for s in words if r.randrange(3)}) for _ in range(2)]
        ts[n]=Param(n,a,b,A,B,L)
    rows=endpoints(ts,L)
    a,b=[product_min([[p[i] for p in row] for row in rows],L) for i in range(2)]
    names=[s for t in ts.values() for s,i in t.bits.items() if i&t.opt]
    r.shuffle(names)
    p,q=names[::2],names[1::2]
    ss={n:Score(t,L) for n,t in ts.items()}
    def direct(x):
        H=[t.value(t.old^t.mask(s for s in x if len(s)==n)) for n,t in ts.items()]
        return sum(g[0][0] for g in H),sum(g[-1][1] for g in H)
    c={}
    for i,row in enumerate(grid(ss,p,q,L)):
        for j,(u,v) in enumerate(row):
            assert (u,v)==direct(p[:i]+q[:j])
            c[i,j]=1<<(len(a).bit_length()*max(u-a[i+j],v-b[i+j]))
    def value(take):
        i=j=0
        z=c[i,j]
        for k in range(len(names)):
            i+=k in take
            j+=k not in take
            z+=c[i,j]
        return z
    oracle=[]
    for sel in combinations(range(len(names)),len(p)):
        oracle.append(value(sel))
        cases+=1
    score,h,x=optimize(ss,p,q,a,b,L,10000)
    assert min(oracle)==score==value([i for i,s in enumerate(x) if s in p])
    assert [s for s in x if s in p]==p and [s for s in x if s in q]==q
print(cases,dict(L))
