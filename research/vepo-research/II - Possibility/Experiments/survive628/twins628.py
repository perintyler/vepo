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

def counter(rows,V,w,W):
    def bits(S):return sum(W[i] for i in S)
    def solve(rows):
        free=scope(rows)
        while rows:
            w.charge('rows',len(rows))
            units={row[0] for row in rows if len(row)==1}
            hidden={t for c in rows for t in c if abs(t)<offset}
            units.update(t for t in hidden if -t not in hidden)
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
        if not rows:return 1<<bits(free)
        w.charge('component',sum(map(len,rows)))
        return prod(component(g) for g in groups(rows))<<bits(free-scope(rows))
    @cache
    def component(rows):
        w.charge('states',1,200000)
        w.charge('memo',sum(map(len,rows)),2000000)
        B=scope(rows)
        cnt=Counter(t for r in rows for t in r)
        pivot=min(B or set(map(abs,cnt)),key=lambda i:(-cnt[i]-cnt[-i],i))
        def branch(units):return solve(rows+tuple((t,) for t in units))
        if not B:return int(branch([pivot]) or branch([-pivot]))
        if not cnt[pivot]:
            links=defaultdict(set)
            for r in rows:
                for t in r:
                    if t<=-offset and -t not in cnt:
                        links[-t].add(tuple(i for i in r if i!=t))
            twins=sorted(i for i in links if links[i]==links[pivot])
            if len(twins)>1:
                w['twins']+=len(twins)-1
                return branch([-j for j in twins])+((1<<bits(twins))-1)*branch(twins)
        return ((1<<W[pivot])-1)*branch([pivot])+branch([-pivot])
    try:return solve(rows)<<bits(V-scope(rows))
    finally:component.cache_clear()

from run628 import inputs628
from math import prod
def merge(Q,Y):
    links=defaultdict(set)
    for row in Q:
        for t in row:
            if abs(t) in Y:
                assert t<0
                links[-t].add(tuple(x for x in row if x!=t))
    rep={}
    alias={i:rep.setdefault(frozenset(links[i]),i) for i in sorted(Y)}
    out={tuple(sorted(-alias[-t] if -t in Y else t for t in row)) for row in Q}
    assert all(len(set(row))==len(row) for row in out)
    return tuple(sorted(out)),Counter(alias.values())
def check(name,limit):
    V,C,D=inputs628(name)
    w=Work()
    Q,A=project(V,C,D,w,False,limit)
    print(name,limit,len(Q),dict(w))
    Q,W=merge(Q,{offset+j for j in D})
    H={abs(t) for row in Q for t in row if abs(t)<offset}
    print("fold",len(Q),len(W),len(H))
    w=Work()
    try:
        L,A=project(H,Q,{},w,False,1000000)
        assert not w['left'] and all(t<-offset for row in L for t in row)
        stats=Counter()
        for row in L:stats[len(row)]+=prod(W[-t] for t in row)
        print("clauses",len(L),sum(stats.values()),stats)
        cnt=counter(L,set(W),w,W)
        print("count",cnt,log2(cnt))
    except OverflowError as exc:print("limit",str(exc))
    finally:print(dict(w))
if __name__=="__main__":
    for name in ["direct","ground"]:check(name,40)
