from fractions import Fraction as F
from math import comb,exp
units=250000+1024*400
assert units<=750000
def laws(r,t):
    # Small finite illustration of the lower, independent of upper regime.
    h=F(r,32*t)
    m=8192*r*t
    nodes=[h*F(i*i,r*r) for i in range(r+1)]
    d=F(1,m)
    z={d:F(1)}
    for u in nodes:
        v=F(1)
        for w in nodes:
            if w!=u:v*=(d-w)/(u-w)
        z[u]=-v
    s=sum(x for x in z.values() if x>0)
    P={x:-a/s for x,a in z.items() if a<0}
    Q={x:a/s for x,a in z.items() if a>0}
    assert 1-P[0]<=F(1,64) and 1-Q[d]<=F(1,64)
    assert all(sum(x*v**j for v,x in z.items())==0 for j in range(r+1))
    return P,Q,h
def TV(p,q):
    return sum(abs(p.get(x,0)-q.get(x,0)) for x in p.keys()|q.keys())/2
def block(p,h,s):
    return {(b,x):sum(w*(u/h if b else 1-u/h)*comb(s,x)*u**x*(1-u)**(s-x)
                      for u,w in p.items()) for b in (0,1) for x in range(s+1)}
from itertools import product
def mass(p,tape):
    k=sum(tape)
    return sum(w*u**k*(1-u)**(len(tape)-k) for u,w in p.items())
def thinned(p,h,tape):
    val=F(0)
    for j,b in enumerate(tape):
        if any(tape[:j]):break
        rest=tape[j+1:]
        k=sum(rest)
        val+=(1-h)**j*h*sum(w*(u/h if b else 1-u/h)*u**k*(1-u)**(len(rest)-k)
                          for u,w in p.items())
    if not any(tape):val+=(1-h)**len(tape)
    return val
def tree(p):
    hist={}
    def visit(x,y):
        # Alternate, switch after hits, then abandon on mixed evidence.
        k=len(x)+len(y)
        if k>=9 or sum(x)+sum(y)>=3:
            hist[x,y]=mass(p,x)*mass(p,y)
            return
        take_a=(k+sum(x)+sum(y))%2==0
        for b in (0,1):
            if take_a:visit(x+(b,),y)
            else:visit(x,y+(b,))
    visit((),())
    assert sum(hist.values())==1
    return hist,sum((len(x)+len(y))*v for (x,y),v in hist.items())
for r in (1,2,3):
    P,Q,h=laws(r,9)
    for tape in product((0,1),repeat=7):
        for p in (P,Q):assert mass(p,tape)==thinned(p,h,tape)
    worst=max(TV(block(P,h,s),block(Q,h,s)) for s in range(9))
    p,b=tree(P)
    q,c=tree(Q)
    assert TV(p,q)<=min(b,c)*h*worst and worst<=3*F(1,4)**r
    print(r,float(worst),float(TV(p,q)),float(min(b,c)*h*worst))
print("units",units)
