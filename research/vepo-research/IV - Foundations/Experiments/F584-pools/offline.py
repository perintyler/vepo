from itertools import product
from fractions import Fraction as F
from math import log,log2
from collections import defaultdict

m=6
units=8*7**2*15*80+80000
assert units<=750000

def dist(o):
    return [F(3 if o>>(i//2)&1==i%2 else 1,10*m) for i in range(m)]+[F(4,5)]
def logrun(x,y):
    t=[]
    def ask(w,mask):
        ans=mask>>(x if w==0 else y)&1
        t.append((w,mask,ans))
        return ans
    a=ask(0,7)
    b=ask(1,56 if a else 7)
    c=ask(0,5 if b else 48)
    if a+c!=1:ask(1,6 if a else 24)
    if not b:ask(0,8)
    return tuple(t)
def kl(p,q):
    return sum(float(u)*log(float(u/q[x])) for x,u in p.items())
def transcript(o):
    probs=dist(o)
    p=defaultdict(F)
    for x,y in product(range(m+1),repeat=2):p[logrun(x,y)]+=probs[x]*probs[y]
    assert sum(p.values())==1
    return p
def partition(w,fixed):
    return [logrun(x,fixed) if not w else logrun(fixed,x) for x in range(m+1)]
def push(o,rows):
    out=defaultdict(F)
    for t,p in zip(rows,dist(o)):out[t]+=p
    return out
for o in range(8):
    p=transcript(o)
    d=sum(len(t)*v for t,v in p.items())
    whole=sum(kl(p,transcript(o^1<<i)) for i in range(3))
    parts=0
    for w in range(2):
        for x,v in enumerate(dist(o)):
            rows=partition(w,x)
            a=push(o,rows)
            s=0
            for i in range(3):
                b=push(o^1<<i,rows)
                s+=kl(a,b)
            L=len(a)
            depth=sum(vv*sum(j==w for j,_,_ in t) for t,vv in a.items())
            assert depth>=L*log2(L)/(10*m)-1e-12
            assert s<=0.4*L/m+1e-12
            parts+=float(v)*s
    assert abs(parts-whole)<1e-12
    print(o,len(p),d,round(whole,8))
# sparse recovery or dense declaration with bounded OR pools
def identify(R,n,b,L):
    seen=[]
    calls=0
    for start in range(0,n,b):
        live=list(range(start,min(start+b,n)))
        while live:
            calls+=1
            if not any(i in R for i in live):break
            if len(seen)==L:return None,calls
            sub=live
            while len(sub)>1:
                h=len(sub)//2
                calls+=1
                sub=sub[:h] if any(i in R for i in sub[:h]) else sub[h:]
            seen+=sub
            live.remove(sub[0])
    return set(seen),calls
for bits in range(256):
    R={i for i in range(8) if bits>>i&1}
    for b in (1,2,4,8):
        out,c=identify(R,8,b,2)
        assert out==(R if len(R)<=2 else None)
        assert c<=8//b+2*(1+log2(b))
print("units",units)
