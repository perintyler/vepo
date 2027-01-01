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
        if not u:return h,((0,h),)
        if k==1:
            return ((3*u*u+5*u+4*h*(u+2))*(1<<u))//8,((u,h),)
        options=[]
        losses=0
        for q in range(0,u+1):
            if q:losses+=f(u-q,h+q-1,k)[0]
            for t in (range(h+1) if brute else sorted({0,h})):
                if not (t+q):continue
                tick()
                val=((q+t)<<u)+losses+f(u-q,h-t,k-1)[0]
                options.append((val,(q,t)))
        s=min(v for v,a in options)
        opt=tuple(a for v,a in options if v==s and a[0]>0)
        assert opt,(u,h,k,options)
        return s,opt
    return f

value=exact(8,False)
def pick(u,h,k,rule):
    v,opt=value(u,h,k)
    return v,min(opt,key=lambda a:((-1 if rule&1 else 1)*a[0],(-1 if rule&2 else 1)*a[1]))

for k in range(2,9):
    for u in range(1,81):
        for h in range(81-u):value(u,h,k)
    for rule in range(4):
        witness=[(u,h,pick(u,h,k,rule)[1]) for u in range(1,81) for h in range(81-u) if pick(u,h,k,rule)[1][1]]
        vio=[(u,h,pick(u,0,k,rule)[1],pick(u,h,k,rule)[1]) for u in range(1,81) for h in range(81-u) if pick(u,h,k,rule)[1][0]<pick(u,0,k,rule)[1][0]]
        print('k rule mixed widths',k,rule,len(witness),witness[:2],len(vio),vio[:2])
print(ct)
