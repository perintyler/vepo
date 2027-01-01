from itertools import product, combinations_with_replacement
from functools import cache
from collections import Counter
import sys
print(sys.version)
ct=Counter()
def canon(s):
    z=tuple(sorted((x,y) for x,y in s if min(x,y)>=0))
    return min(z,tuple(sorted((y,x) for x,y in z)))
def nxt(s,mask,v):
    return canon((a-((mask>>i&1) and not v),b-(not(mask>>i&1) and v)) for i,(a,b) in enumerate(s))
def guess(a,b,c,d):
    return max(a+b,c+d,1+a+b+c+d-min(max(a,d),max(b,c)))
@cache
def cap(s):
    ct['states']+=1
    if len(s)==0:return -1
    if len(s)==1:return sum(s[0])
    best=0
    for mask in range(1<<len(s)):
        ct['split']+=1
        assert ct['states']<=550000 and ct['split']<=3500000
        best=max(best,1+min(cap(z) for v in (0,1) if (z:=nxt(s,mask,v))!=s))
    return best
for a,b,c,d in product(range(14),repeat=4):
    if (a,b)>(c,d):continue
    s=canon([(a,b),(c,d)])
    u=cap(s)
    v=guess(a,b,c,d)
    ct[u-v]+=1
    if u!=v and ct[u-v]<=4:print(s,u,v,flush=True)
print(ct)
for m in range(9):
    print(m,cap(((m,m),)*3),ct,flush=True)
