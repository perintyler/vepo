from math import comb
from random import Random
from witness_plan import plan
from itertools import combinations
r=Random(215)
ops=0
def test(prices,offers):
    global ops
    n=len(offers)
    k=len(prices)
    best=0
    for S in range(1<<k):
        assert ops<420000
        ops+=1
        cost=sum(c for i,c in enumerate(prices) if S>>i&1)
        t=sum(1 for p in offers if p is not None and S>>p[0]&S>>p[1]&1)
        best=max(best,comb(n,2)-comb(n-t,2)-cost)
    lo,hi=0,comb(n,2)
    flags=[]
    for budget in (1,5,(1<<(k+1))-1):
        p=plan(prices,offers,budget=budget)
        assert p.nodes<=budget and p.cuts<=p.nodes*n.bit_length()
        assert p.row_caps==tuple(i for i,pair in enumerate(offers) if pair and set(pair)<=set(p.providers))
        assert p.price==sum(prices[i] for i in p.providers)
        assert p.net==n*n-p.reads-p.price==comb(n,2)-comb(n-len(p.row_caps),2)-p.price
        assert lo<=p.net<=best<=p.upper<=hi
        lo,hi=p.net,p.upper
        flags.append(int(lo==hi))
    assert lo==hi
    return flags
for k in range(2,10):
    data=[0]*3
    edges=list(combinations(range(k),2))
    for _ in range(210):
        n=r.randrange(1,23)
        offers=tuple(r.choice([None]+edges) for _ in range(n))
        prices=tuple(r.randrange(max(1,n*n//k)) for i in range(k))
        data=[x+y for x,y in zip(data,test(prices,offers))]
    print(k,data,ops,flush=True)
print('large',plan((4,)*32,tuple((i%32,(i+1)%32) for i in range(128)),budget=7))
