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
def encode(F,H,q,t):
    if not F:
        if len(H)<3:return H
        return H[-1:]+H[:-1]
    if q==1:B=F[:1]
    elif q==2:B=F[-1:]+F[:1]
    else:B=F[-2:][::-1]+F[:q-2]
    return B+(H[-1:]+H[:-1] if t else ())
def priority(L):
    if len(L)==1 or L[0]<L[1]:return L[0],1,0
    if len(L)==2 or L[2]>L[0]:return L[1],0,-L[0]
    if L[1]+1==L[0]:return L[2],0,-L[0]
    return float('inf'),0,0

def build(p,k,mode):
    seen=set()
    deps=defaultdict(set)
    aliases=defaultdict(set)
    def visit(F,H,j,prev):
        if not F and not H:return
        assert stats['visits']<2430000
        stats['visits']+=1
        q,t=pick(len(F),len(H),j,1)[1]
        L=encode(F,H,q,t) if mode else F[:q]+H[:t]
        aliases[L].add(bool(F))
        if mode:
            assert len(set(L))==len(L)==q+t and set(L[:q])<=set(F) and set(L[q:])==set(H[:t])
            if F:
                assert len(F)==F[-1]-F[0]+1
                assert not H or H[-1]>F[-1]
                if 0<len(H)<=2:assert H[0]>F[-1]
                assert priority(L)==((F[0],1,0) if q==1 else (F[0],0,-F[-1]))
            if prev:assert priority(prev)<priority(L),(p,k,prev,L,F,H,j)
        if prev:deps[L].add(prev)
        else:deps[L]
        key=F,H,j
        if key in seen:return
        assert stats['states']<435000
        stats['states']+=1
        seen.add(key)
        visit(tuple(x for x in F if x not in L[:q]),H[t:],j-1,L)
        for i in range(q):visit(tuple(x for x in F if x not in L[:i+1]),tuple(sorted(H+L[:i])),j,L)
    visit(tuple(range(p)),(),k,None)
    try:list(TopologicalSorter(deps).static_order());cycle=False
    except CycleError:cycle=True
    if mode:assert not cycle
    return len(deps),sum(len(x)==2 for x in aliases.values()),cycle
for k in range(1,10):
    for p in range(max(k,2),15):
        print(p,k,build(p,k,False),build(p,k,True),stats)
print(ct,stats)

