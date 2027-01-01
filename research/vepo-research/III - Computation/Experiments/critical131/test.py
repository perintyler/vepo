from functools import cache
from itertools import combinations
from collections import Counter
import sys
ct=Counter()
def canon(rows):
    a=tuple(sorted((x,y) for x,y in rows if min(x,y)>=0))
    return min(a,tuple(sorted((y,x) for x,y in a)))
def nxt(s,mask,d):
    return canon([(a-((mask>>i&1) and not d),b-(not(mask>>i&1) and d)) for i,(a,b) in enumerate(s)])
@cache
def w(s,t):
    ct['states']+=1
    assert ct['states']<=500000 and ct['trans']<=3500000
    if not s:return False
    if max(a+b for a,b in s)>=t:return True
    if len(s)==1:return False
    if len(s)==2 and sum(a+b+1 for a,b in s)<=t:return False
    for amount in sorted(range(len(s)+1),key=lambda x:abs(x*2-len(s))):
        for ix in combinations(range(len(s)),amount):
            if any(i and s[i]==s[i-1] and i-1 not in ix for i in ix):continue
            mask=sum(1<<i for i in ix)
            left=nxt(s,mask,0)
            right=nxt(s,mask,1)
            ct['trans']+=2
            if left!=s and w(left,t-1) and w(right,t-1):return True
            if left==s and w(right,t-1) and w(left,t-1):return True
    return False
for m in range(1,13):
    for l in range(2,5):
        s=((m,m),)*l
        ok=w(s,4*m)
        print(m,l,ok,ct,flush=True)
        if ok:break

