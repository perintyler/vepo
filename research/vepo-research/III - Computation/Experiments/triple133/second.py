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
    return 1+a+b+c+d-max(min(a,c),min(b,d))
@cache
def cap(s):
    ct['states']+=1
    if len(s)==0:return -1
    if len(s)==1:return sum(s[0])
    if len(s)==2:return guess(*s[0],*s[1])
    best=0
    for mask in range(1<<len(s)):
        ct['split']+=1
        assert ct['states']<=550000 and ct['split']<=3500000
        best=max(best,1+min(cap(z) for v in (0,1) if (z:=nxt(s,mask,v))!=s))
    return best

from itertools import combinations
def potential(s):
    if len(s)<3:return cap(s)
    x,y=zip(*s)
    return max(max(guess(*a,*b) for a,b in combinations(s,2))+1,(sum(x)+sum(y)+max(x+y))//2+2)
for m in range(1,10):
    seen=set()
    for t in combinations_with_replacement(product(range(m+1),repeat=2),3):
        s=canon(t)
        if max(map(max,s))!=m or s in seen:continue
        seen.add(s)
        v=potential(s)
        u=cap(s)
        ct['over',m]+=u>v
        ct['under',m]+=u<v
        if u>v and (u-v>1 or ct["over",m]<=2) and ct["over",m]<10:print(m,s,u,v)
    print(m,ct['over',m],ct['under',m],len(seen),cap(((m,m),)*3),ct['states'],flush=True)

