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
            if ct['trans']>=3499000:raise RuntimeError(ct)
            ct['trans']+=2
            if left!=s and w(left,t-1) and w(right,t-1):choice[s,t]=mask;return True
            if left==s and w(right,t-1) and w(left,t-1):choice[s,t]=mask;return True
    return False

choice={}
for m in [9,10,12,15]:
    s=((m,m),)*4
    z=w(s,4*m)
    print(m,z,ct,flush=True)
    if not z:break
    for word in ['01'*(2*m),'0'*4*m,'0011'*m]:
        state=s
        for u,d in enumerate(word):
            if (state,4*m-u) not in choice:break
            q=choice[state,4*m-u]
            if m==9:print(u,state,bin(q),d)
            state=nxt(state,q,int(d))

