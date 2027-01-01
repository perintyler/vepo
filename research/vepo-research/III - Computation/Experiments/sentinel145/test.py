from functools import cache
from collections import Counter
cnt=Counter()
def create(full):
    @cache
    def value(u,h,k,seen):
        assert cnt['states']<440000
        cnt['states']+=1
        if not u:return h,(0,h,0)
        opts=[]
        loss=0
        for q in range(1,u+1):
            loss+=value(u-q,h+q-1,k,True)[0]
            if seen:
                opts.append((((q+1)<<u)+loss+value(u-q,h+q,k,True)[0],(q,0,1)))
            if k==1:
                if q==u:opts.append((((q+h)<<u)+loss,(q,h,0)))
            else:
                for t in (range(h+1) if full else sorted({0,h})):
                    opts.append((((q+t)<<u)+loss+value(u-q,h-t,k-1,seen)[0],(q,t,0)))
            assert cnt['actions']+len(opts)<2850000
        cnt['actions']+=len(opts)
        return min(opts)
    return value
pick=create(False)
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

best=exact(8,False)

brute=create(True)
for n in range(19):
    for u in range(n+1):
        for k in (1,2):
            for seen in (False,True):
                assert pick(u,n-u,k,seen)==brute(u,n-u,k,seen)
for p in (4,5,6,7,8,9,10,12,16,24,32,48,64,80):
    v,a=pick(p,0,2,False)
    print('p action mean baseline rate',p,a,v/2**p,best(p,0,2)[0]/2**p,v/p/2**p,cnt,ct)
    assert cnt['actions']+ct['actions']<2650000

