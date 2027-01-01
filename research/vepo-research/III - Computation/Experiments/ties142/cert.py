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

from collections import defaultdict
from graphlib import TopologicalSorter,CycleError
stats=Counter()
def encode(H):
    if len(H)==2 and H[1]>H[0]+1:return H
    return H[::-1]
def rank(p,L):
    # k=2 schedule from syntax of list, including possibly terminal aliases
    if len(L)==1 and L[0]>=p-3:return L[0],3,0
    if len(L)>=2 and L[-1] in (p-3,p-2) and L[0]>L[-1]+1 and L[:-1]==tuple(range(L[0],p)):
        return L[-1],2,L[0]
    if L==tuple(range(L[0],p)):return L[0],1,0
    return L[0],0,0
for k in range(1,10):
    for p in range(max(k,2),14):
        seen=set()
        deps=defaultdict(set)
        active=set()
        def visit(F,H,j,prev):
            if not (F or H):return
            assert stats['visits']<2350000
            stats['visits']+=1
            q,t=pick(len(F),len(H),j,1)[1]
            L=F[:q]+H[:t] if F else encode(H)
            if F:active.add(L)
            if prev:deps[L].add(prev)
            else:deps[L]
            key=(F,H,j)
            if key in seen:return
            assert stats['states']<390000
            stats['states']+=1
            seen.add(key)
            visit(F[q:],H[t:],j-1,L)
            for i in range(q):visit(F[i+1:],H+F[:i],j,L)
        visit(tuple(range(p)),(),k,None)
        if k==2:
            for v,adj in deps.items():
                if v not in active:continue
                for w in adj:
                    assert stats['visits']<2350000
                    stats['visits']+=1
                    assert rank(p,w)<rank(p,v),(p,w,v,rank(p,w),rank(p,v))
        try:
            list(TopologicalSorter(deps).static_order())
            cycle=False
        except CycleError:cycle=True
        assert cycle==(3<=k<=p-2),(p,k,cycle)
        print(k,p,cycle,len(deps),stats)
print(ct,stats)

