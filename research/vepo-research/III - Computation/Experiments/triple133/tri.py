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


for h in (1,2,3,4,5):
    s=((h,2*h),(2*h,h),(h,h))
    print(h,cap(canon(s)),5*h+2,[(mask,tuple(cap(nxt(s,mask,v)) for v in (0,1))) for mask in range(1,7)],ct,flush=True)
