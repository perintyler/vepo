from search430 import *
from itertools import permutations, product
from random import Random
r=Random(430)
L=Work()
tested=0
for _ in range(16):
    ts={}
    for n in [2,3]:
        words=list(map(bytes,product(b"ab",repeat=n)))
        a,b=[set(r.sample(words,r.randint(1,2))) for _ in range(2)]
        A,B=[Counter({s:r.randint(1,25) for s in words if r.randrange(3)}) for _ in range(2)]
        ts[n]=Param(n,a,b,A,B,L)
    C=endpoints(ts,L)
    a,b=[product_min([[p[i] for p in row] for row in C],L) for i in range(2)]
    names=[s for t in ts.values() for s,i in t.bits.items() if i&t.opt]
    def score(path):
        d={n:t.old for n,t in ts.items()}
        best=0
        for k,s in enumerate(path,1):
            n=len(s)
            d[n]^=ts[n].bits[s]
            h=[t.value(d[n]) for n,t in ts.items()]
            best=max(best,sum(g[0][0] for g in h)-a[k],sum(g[-1][1] for g in h)-b[k])
        return best
    z=min(map(score,permutations(names)))
    for rev in (False,True):
        q,acc,path=search(ts,a,b,256,rev,L)
        assert score(path)==q==z
    tested+=1
print(tested,dict(L))
reg=[0,2,3,10,3,10,1,0]
assert min(max(reg[x],reg[x|y]) for x,y in permutations([1,2,4],2))==3
assert reg[1]==min(reg[i] for i in [1,2,4]) and min(reg[1|y] for y in [2,4])==10
