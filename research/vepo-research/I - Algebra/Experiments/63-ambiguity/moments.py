"""Exact length polynomial for division by (empty + one letter)."""
from itertools import product
from collections import Counter
from math import prod

def falling(c):
    f=[1]
    for x in range(c+1):
        f=[(f[i-1] if i else 0)-x*(f[i] if i<len(f) else 0) for i in range(len(f)+1)]
    return f

def quotient(graph,z):
    T,v,b=graph
    tail=len(T)
    rows=[{} for _ in range(tail+1)]
    for i,line in enumerate(T):
        for a,j,w in line:
            r=rows[i].setdefault(a,Counter())
            r[j]+=w
            if j in b:
                r[tail]+=w*b[j]
    rows[tail][z]={tail:-1}
    start=dict(v)
    y=sum(v[i]*b.get(i,0) for i in v)
    if y:
        start[tail]=y
    return rows,start,tail

def arrivals(rows,start,tail,k,c):
    result=Counter()
    target=(tail,)*k
    active=Counter()
    for group in product(start,repeat=k):
        active[tuple(sorted(group))]+=prod(start[i] for i in group)
        c['initial']+=1
    n=0
    while active:
        assert n<=tail
        result[n]+=active.pop(target,0)
        new=Counter()
        for group,x in active.items():
            if not x:
                continue
            c['active']+=1
            for a in rows[group[0]]:
                options=[rows[i].get(a,{}) for i in group]
                if not all(options):
                    continue
                for targets in product(*options):
                    c['steps']+=1
                    assert c['steps']<5000000
                    new[tuple(sorted(targets))]+=x*prod(o[t] for o,t in zip(options,targets))
        n+=1
        active=new
    return result

def numerator(graph,z,cap,c):
    rows,start,tail=quotient(graph,z)
    p=Counter()
    for k,v in enumerate(falling(cap)):
        if not v:
            continue
        h=arrivals(rows,start,tail,k,c)
        for n,w in h.items():
            p[n]+=v*w
            p[n+1]+=v*w*(-1)**k
    return {i:x for i,x in p.items() if x}

def evaluate(graph,z,cap,t,c,mod=None):
    """Evaluate numerator by one DAG sweep for each nonconstant monomial."""
    rows,start,tail=quotient(graph,z)
    def reduce(x):
        return x if mod is None else x%mod
    total=0
    for k,v in enumerate(falling(cap)):
        if not v:
            continue
        buckets=[{} for _ in range(k*tail+1)]
        def push(group,w):
            bucket=buckets[sum(group)]
            key=tuple(sorted(group))
            bucket[key]=reduce(bucket.get(key,0)+w)
        for group in product(start,repeat=k):
            push(group,prod(start[i] for i in group))
        for bucket in buckets[:-1]:
            for group,x in bucket.items():
                if not x:
                    continue
                for a in rows[group[0]]:
                    options=[rows[i].get(a,{}) for i in group]
                    if not all(options):
                        continue
                    for targets in product(*options):
                        c['steps']+=1
                        assert c['steps']<4500000
                        push(targets,x*t*prod(o[j] for o,j in zip(options,targets)))
        h=buckets[-1].get((tail,)*k,0)
        total=reduce(total+v*h*(1+t*(-1)**k))
    return total
