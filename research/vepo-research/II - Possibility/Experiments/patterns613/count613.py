from part613 import *
from functools import cache
from math import prod,log2

def groups(rows):
    parent={}
    def find(i):
        i=abs(i)
        while parent.setdefault(i,i)!=i:
            i=parent[i]
        return i
    for row in rows:
        v=find(row[0])
        for t in row[1:]:
            u=find(t)
            if u!=v:parent[u]=v
    out=defaultdict(list)
    for row in rows:out[find(row[0])].append(row)
    return [tuple(g) for g in out.values()]

def scope(rows):
    return {abs(t) for row in rows for t in row if abs(t)>=offset}

def counter(rows,V,w):
    @cache
    def solve(rows):
        w.charge('states',1,200000)
        w.charge('memo',sum(map(len,rows)),2000000)
        B=scope(rows)
        free=B.copy()
        while rows:
            w.charge('rows',len(rows))
            units={row[0] for row in rows if len(row)==1}
            if not units:break
            if any(-t in units for t in units):return 0
            free.difference_update(map(abs,units))
            nextrows=set()
            for c in rows:
                if units.isdisjoint(c):
                    rest=tuple(t for t in c if -t not in units)
                    if not rest:return 0
                    nextrows.add(rest)
            rows=tuple(sorted(nextrows))
        if not rows:return 1<<len(free)
        now=scope(rows)
        w.charge('component',sum(map(len,rows)))
        parts=groups(rows)
        factor=1<<(len(free)-len(now))
        if len(parts)>1:return factor*prod(solve(g) for g in parts)
        cnt=Counter(abs(t) for r in rows for t in r if not now or abs(t)>=offset)
        pivot=min(cnt,key=lambda i:(-cnt[i],i))
        def branch(t):
            return solve(tuple(sorted((*rows,(t,)))))
        if now:return factor*(branch(pivot)+branch(-pivot))
        return factor*int(branch(pivot) or branch(-pivot))
    result=solve(rows)<<(len(V)-len(scope(rows)))
    solve.cache_clear()
    return result

def run(exact,limit=400):
    V,C,D,L,N=inputs()
    w=Work()
    try:
        Q,A=project(V,C,D,w,exact,limit)
        print('projection',exact,len(Q),len(scope(Q)),w['left'])
        v=counter(Q,{offset+j for j in D},w)
        print('count',exact,v,log2(v))
    finally:print('work',dict(w))
if __name__=='__main__':
    run(False)
    run(True)
