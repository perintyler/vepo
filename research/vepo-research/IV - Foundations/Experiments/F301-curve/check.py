from fractions import Fraction as F
from itertools import combinations,product
from math import prod,comb
cost=0
def tick(n):
    global cost
    assert cost+n<=1300000
    cost+=n
def g(x):
    a,b,c,d=[(x>>i)&1 for i in range(4)]
    return (a and b) or (a and c) or (b and d) or (a and d)
def options(s):
    p=[(s*s-s/2)/(1-s/2),s/2,F(1,2),s/2]
    assert min(p)>0 and max(p)<1
    tick(256)
    weights={x:prod(b if x>>j&1 else 1-b for j,b in enumerate(p)) for x in range(16)}
    tab={}
    for q in range(16):
        t=sum(w for x,w in weights.items() if g(x&q))
        f=sum(w for x,w in weights.items() if not g(x|15^q))
        tab[q]=t,f
    assert tab[5]==(p[0]/2,0) and tab[3]==tab[9]==(s*p[0]/2,1-s*s)
    assert tab[10][1]==0 and tab[10][0]<p[0]/2
    assert all(not t for q,(t,f) in tab.items() if q.bit_count()<2 or q in [6,12])
    return tab
def curves(m):
    delta=F(1,16*4**m)
    s=[1-delta*(1<<i) for i in range(m)]
    tabs=list(map(options,s))
    C=prod(q[5][0] for q in tabs)
    X=[prod(v for i,v in enumerate(s) if mask>>i&1) for mask in range(1<<m)]
    tick(len(X))
    assert all(abs(x-(1-delta*j))<delta/8 for j,x in enumerate(X))
    assert len(set(X))==1<<m
    if m<=4:
        choices=set()
        tick(comb(4*m,2*m))
        for q in combinations(range(4*m),2*m):
            z=sum(1<<i for i in q)
            values=[tab[z>>(4*i)&15] for i,tab in enumerate(tabs)]
            choices.add((prod(v[0] for v in values),1-prod(1-v[1] for v in values)))
        for x in X:
            tick(len(choices))
            assert max((2*x*t/C+f,t,f) for t,f in choices)==(1+x*x,C*x,1-x*x)
    # A single trim at the end. Use a geometric grid and compare supporting scores.
    retained={}
    for x in X:
        j=0
        while x*F(101,100)**j<1:j+=1
        retained[j]=min(x,retained.get(j,x))
    tick(len(X)*len(retained))
    ratio=min(max((2*x*y+1-y*y)/(1+x*x) for y in retained.values()) for x in X)
    print(m,len(X),len(retained),float(ratio),cost,flush=True)
for m in (1,2,3,4,6,9,12):curves(m)
