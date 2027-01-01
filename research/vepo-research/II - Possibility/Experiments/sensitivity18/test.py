from contract import *
from diagram import evaluate
import random

def models(n,f):
    return [m for m in range(1<<n) if all(not (m>>(-i-1))&1 or (m>>(j-1))&1 for i,j in f)]
def oracle(n,r,e):
    x=models(n,r)
    y=models(n,r+e)
    out=Counter()
    for p in range(1<<n):
        def score(m): return 2*(p&m).bit_count()-m.bit_count()
        old=max(x,key=lambda m:(score(m),-m))
        new=max(y,key=lambda m:(score(m),-m))
        d=(score(old)-score(new))*(2*n+1)+new.bit_count()-old.bit_count()
        assert (d>0)==(old!=new)
        out[d]+=1
    return out
rng=random.Random(1826)
inputs=counts=pairs=0
for n in range(2,9):
    for j in range(14):
        edges=[(-a,b) for a in range(1,n+1) for b in range(1,n+1) if a!=b]
        rng.shuffle(edges)
        k=rng.randrange(0,n*2-1)
        r=tuple(sorted(edges[:k]))
        e=tuple(sorted(edges[k:k+3]))
        truth=oracle(n,r,e)
        assert truth==Contract(n).compute(r,e),(r,e)
        assert truth==evaluate(n,r,e,'file',False)
        for norm,compact in [(True,True),(True,False),(False,True)]:
            assert truth==run(n,r,e,'fill',norm,compact,Counter()),(r,e)
        inputs+=1
        counts+=1<<n
        pairs+=2<<(2*n)
print('small cases prefs pair upper',inputs,counts,pairs)
