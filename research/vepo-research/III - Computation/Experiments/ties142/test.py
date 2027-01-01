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
from collections import Counter,defaultdict
from graphlib import TopologicalSorter,CycleError

def compile_order(p,K,stats,rule):
    deps=defaultdict(set)
    seen=set()
    def nextstate(fresh,known,k,prev):
        if not fresh and not known:return
        assert stats['decisions']<2999990
        stats['decisions']+=1
        u,h=len(fresh),len(known)
        q,t=pick(u,h,k,rule)[1]
        node=fresh[:q]+(known[:t][::-1] if not q and rule&4 else known[:t])
        typ[node].add(bool(q))
        if prev is not None:deps[node].add(prev)
        else:deps[node]
        state=(fresh,known,k)
        if state in seen:return
        assert stats['states']<349990
        stats['states']+=1
        seen.add(state)
        nextstate(fresh[q:],known[t:],k-1,node)
        for j in range(q):
            nextstate(fresh[j+1:],known+fresh[:j],k,node)
    nextstate(tuple(range(p)),(),K,None)
    stats['edges']+=sum(map(len,deps.values()))
    stats['nodes']+=len(deps)
    return {node:i for i,node in enumerate(TopologicalSorter(deps).static_order())}

stats=Counter()
for rule in range(8):
    for k in range(2,7):
        verdict=[]
        seen=False
        for p in range(k,12):
            typ=defaultdict(set)
            try:
                compile_order(p,k,stats,rule)
                verdict.append('.')
            except CycleError as e:
                if not seen:print('example',rule,k,p,e.args[1])
                seen=True
                verdict.append('x')
            if k==2 and p==11:print('aliases',rule,[a for a,b in typ.items() if len(b)>1])
        print('rule',rule,'k',k,'', ''.join(verdict))
print(stats,ct)
for k in range(2,9):
    for u in range(1,81):
        for h in range(81-u):value(u,h,k)
print('count table',ct)
for k in (2,3,4):
    for u in range(1,10):print('k,u',k,u,[value(u,h,k)[1] for h in range(5)])

