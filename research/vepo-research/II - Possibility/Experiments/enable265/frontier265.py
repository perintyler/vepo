from transfer263 import *
from functools import lru_cache

def le(x,y):
    return all(a<=b for a,b in zip(x,y,strict=True))

def frontier(n,test,w):
    S={(2,)*n}
    P=[]
    neg=[]
    @lru_cache(None)
    def ask(q):
        if any(le(q,y)for y in neg):return False
        if any(le(y,q)for y in P):return True
        w.charge('calls',1,256)
        if test(q):return True
        neg.append(q)
        return False
    while S:
        w.charge('boxes',len(S),250000)
        x=max(S)
        if not ask(x):
            S.remove(x)
            continue
        for i in range(n):
            for a in range(x[i]):
                y=x[:i]+(a,)+x[i+1:]
                if ask(y):
                    x=y
                    break
        P.append(x)
        U=set()
        for y in S:
            if le(x,y):
                for i,a in enumerate(x):
                    if a:U.add(y[:i]+(a-1,)+y[i+1:])
            else:U.add(y)
        w.charge('pareto',len(U)**2)
        S={y for y in U if not any(z!=y and le(y,z)for z in U)}
    return sorted(P),sorted(y for y in neg if not any(z!=y and le(y,z)for z in neg))

def scan_once(data,w):
    paths=sorted(set.union(*[set(d)for d in data]))
    D=[[d.get(p,b'')for d in data]for p in paths]
    declarations=defaultdict(list)
    uses=defaultdict(int)
    for i,row in enumerate(D):
        variants=defaultdict(int)
        for j,v in enumerate(row):variants[v]|=1<<j
        for v,m in variants.items():
            w.charge('scan',len(v))
            for line in lines(v):
                w.charge('rows',1)
                for name,head in scan(line):
                    if head:declarations[name].append((i,line,m))
                    else:uses[name,i,line]|=m
    return D,declarations,uses

def derive(raw,F,M,w):
    D,decl,uses=raw
    seen=[]
    for row in D:
        d={}
        for i in indices(M):d.setdefault(row[i],i)
        seen.append(sum(1<<j for j in d.values()))
    B=set()
    unique={}
    def add(pairs):
        w.charge('candidate',1)
        z={}
        for i,m in pairs:z[i]=z.get(i,F)&m
        if all(z.values()):B.add(tuple(sorted((i,m)for i,m in z.items()if m!=F)))
    for name,sites in decl.items():
        w.charge('sites',len(sites))
        H=[(i,r,m&F)for i,r,m in sites if m&F]
        if not H or union(m for i,r,m in H).bit_count()!=sum(m.bit_count()for i,r,m in H):continue
        providers=defaultdict(int)
        for i,r,m in H:providers[i,r]|=m
        unique[name]=providers
        for (i,r,x),(j,s,y)in combinations(H,2):
            if i!=j:add([(i,x),(j,y)])
    t={}
    for key,m in uses.items():
        w.charge('uses',1)
        name,i,line=key
        m&=F
        if not m or name not in unique:continue
        providers=unique[name]
        if m&~union(providers.values()):continue
        t[key]=m
        bad={i:m}
        for (j,r),a in providers.items():
            if a&m:bad[j]=bad.get(j,F)&~a
        add(bad.items())
    assert all(len(b)==2 for b in B)
    _,A=make([list(range(16))for row in D],sorted(B))
    return tuple(seen),A,unique,t
