from functools import cache
from collections import Counter
from math import log2,ceil
import sys
print(sys.version)
ct=Counter()
def tick():
    assert ct['actions']<2999990
    ct['actions']+=1
def exact(limit,brute):
    @cache
    def f(u,h,k):
        assert ct['states']<490000
        ct['states']+=1
        if not u:return h,None
        if k==1:
            return ((3*u*u+5*u+4*h*(u+2))*(1<<u))//8,(u,h)
        options=[]
        losses=0
        for q in range(0,u+1):
            if q:losses+=f(u-q,h+q-1,k)[0]
            for t in (range(h+1) if brute else sorted({0,h})):
                if not (t+q):continue
                tick()
                val=((q+t)<<u)+losses+f(u-q,h-t,k-1)[0]
                options.append((val,(q,t)))
        return min(options)
    return f
full=exact(18,True)
ends=exact(96,False)
for k in range(1,7):
    for p in range(1,19):
        for h in range(p+1):
            u=p-h
            assert full(u,h,k)[0]==ends(u,h,k)[0]
            ct['agree']+=1
for p in (8,16,32,64,96):
    for k in range(1,6):
        val,action=ends(p,0,k)
        print(p,k,round(val/(1<<p),4),action,ct,flush=True)

