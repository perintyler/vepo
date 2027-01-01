from functools import cache
from math import inf,ceil
checks=0
@cache
def H(d,k,x):
    global checks
    if not d:return inf
    if not k:return x+1
    checks+=x+1
    return max(q+min(H(d-1,k,x+1-q),H(d,k-1,x)) for q in range(1,x+2))
@cache
def V(y,k,x,s):
    global checks
    if not k:return inf if y==1 and not s else x+int(not s)
    if y==1:return inf
    checks+=x+1
    return max(q+min(V(y-1,k,x+1-q,True),V(y,k-1,x,s)) for q in range(1,x+2))

count=0
for d in range(1,10):
    for x in range(16):
        s=x//d+1
        for active in (False,True):
            prev=None
            for k in range(51):
                h=H(d,k,x)
                v=V(d+1,k,x,active)
                assert x+k*s+1<=h<=x+k*s+1+min(x,d-1)
                assert v==h-1 if active else h-1<=v<=h
                if prev is not None:
                    assert v-prev>=s,(d,x,k,prev,v,s)
                    if k>d*(d-1)//2:assert v-prev==s
                prev=v
                count+=1
        if x%d==d-1:assert H(d,50,x)==s*50+x+d
    print(d,checks,count)
assert checks<=2000000

