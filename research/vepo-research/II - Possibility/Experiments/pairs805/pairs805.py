from collections import Counter,defaultdict
from itertools import combinations,product
from math import comb
from laws804 import Budget,bounded

def project(z,dag,ids,w):
    _,top,mask,choices=dag
    n=len(z.names)
    index={i:j for j,i in enumerate(z.names)}
    keep=sum(1<<index[i] for i in {abs(z.signs[j]) for j in ids})
    links=defaultdict(int)
    def cross(a,b):
        if not a or not b:return
        w.charge('cross',a.bit_count()+b.bit_count())
        for x,y in ((a,b),(b,a)):
            while x:
                bit=x&-x
                links[bit]|=y
                x-=bit
    state={(0,0):0}
    for key in sorted(choices):
        power,arcs=choices[key]
        w.charge('live',1)
        if power:
            fixed,pairs,r=arcs
            u=(fixed&keep)<<n
            cross(u,u)
            low=high=0
            for lo,hi in pairs:
                a,b=lo&keep,hi&keep
                l,h=(a<<n)|b,(b<<n)|a
                cross(l,l);cross(h,h)
                cross(l,u);cross(h,u)
                cross(l,high);cross(h,low)
                if r is None or r<=len(pairs)-2:cross(l,low)
                if r is None or r>=2:cross(h,high)
                low|=l;high|=h
            state[key]=u|low|high
        else:
            options=[]
            scope=0
            for fixed,kids in arcs:
                a=(fixed&keep)<<n
                cross(a,a)
                for child in kids:
                    b=state[child]
                    cross(a,b)
                    a|=b
                scope|=a>>n
                options.append(a)
            merged=0
            for a in options:
                missing=scope&~(a>>n)
                cross(missing,missing);cross(a,missing)
                merged|=a|missing
            state[key]=merged
    assert not (mask&keep)
    full=state[top]
    assert full==keep|(keep<<n)
    def bit(j,value):
        sign=z.signs[j]
        return 1<<(index[abs(sign)]+n*(value==(sign>0)))
    clauses=[]
    w.charge("queries",len(ids)*(len(ids)-1)*2)
    for i,j in combinations(ids,2):
        for s,t in product((0,1),repeat=2):
            a,b=bit(i,s),bit(j,t)
            if a!=b and not links[a]&b:clauses.append((i,s,j,t))
    return clauses
def components(ids,clauses):
    nbr={i:set() for i in ids}
    for i,s,j,t in clauses:
        nbr[i].add(j)
        nbr[j].add(i)
    seen=set()
    for i in ids:
        if i not in seen:
            group={i}
            todo=[i]
            while todo:
                more=nbr[todo.pop()]-group
                todo.extend(more)
                group.update(more)
            seen.update(group)
            yield sorted(group)

def tables(ids,eqs,clauses,w):
    cols={i:tuple(co.get(i,0) for co,b in eqs) for i in ids}
    alone=Counter()
    for group in components(ids,clauses):
        if len(group)==1:
            alone[cols[group[0]]]+=1
            continue
        if len(group)>18:raise OverflowError("component")
        index={i:1<<j for j,i in enumerate(group)}
        forbid=[(index[i]|index[j],index[i]*s+index[j]*t) for i,s,j,t in clauses if i in index]
        size=1<<len(group)
        w.charge('enum',size*(len(forbid)+len(group)*len(eqs)+1))
        tab=Counter()
        for mask in range(size):
            if any(mask&a==b for a,b in forbid):continue
            key=tuple(sum(co.get(i,0) for i in group if mask&index[i]) for co,b in eqs)
            tab[key]+=1
        assert tab
        yield tab
    for col,k in alone.items():
        tab=Counter()
        for i in range(k+1):tab[tuple(v*i for v in col)]+=comb(k,i)
        yield tab

def count(ids,eqs,clauses,w):
    target=tuple(b for co,b in eqs)
    tables0=list(tables(ids,eqs,clauses,w))
    binary=1
    for tab in tables0:binary=bounded(binary*sum(tab.values()))
    def bounds(tab):
        return [(min(v),max(v)) for v in zip(*tab)]
    tables0.sort(key=lambda tab:-sum(h-l for l,h in bounds(tab)))
    low=[0]*len(eqs)
    high=low.copy()
    for tab in tables0:
        for i,(l,h) in enumerate(bounds(tab)):
            low[i]+=l;high[i]+=h
    dp={target:1}
    for tab in tables0:
        w.charge("live",1)
        for i,(l,h) in enumerate(bounds(tab)):
            low[i]-=l;high[i]-=h
        nxt={}
        w.charge("dot",len(dp)*len(tab)*(1+len(eqs)))
        for vec,m in tab.items():
            for rem,n in dp.items():
                key=tuple(a-b for a,b in zip(rem,vec))
                if all(l<=v<=h for l,v,h in zip(low,key,high)):
                    if key not in nxt:
                        if len(nxt)>=250000:raise OverflowError("frontier")
                        w.charge("dp",1,2000000)
                    nxt[key]=bounded(nxt.get(key,0)+n*m)
        dp=nxt
    return binary,dp.get((0,)*len(eqs),0)

