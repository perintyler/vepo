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
        if not rows:return 1<<len(free)
        w.charge('component',sum(map(len,rows)))
        return prod(component(g) for g in groups(rows))<<(len(free)-len(scope(rows)))
    @cache
    def component(rows):
        w.charge('states',1,200000)
        w.charge('memo',sum(map(len,rows)),2000000)
        B=scope(rows)
        cnt=Counter(t for r in rows for t in r)
        pivot=min(B or set(map(abs,cnt)),key=lambda i:(-cnt[i]-cnt[-i],i))
        def branch(units):return solve(rows+tuple((t,) for t in units))
        if not B:return int(branch([pivot]) or branch([-pivot]))
        special=[i for i in cnt if 0<i<offset]
        if special and max(special)<3000:
            p=min(special,key=lambda i:(-cnt[i]-cnt[-i],i))
            if cnt[p]+cnt[-p]>=max(8,cnt[pivot]+cnt[-pivot]):
                w.charge('overlap',1,20000)
                def side(t,copy):
                    def rename(j):
                        if abs(j)>=offset or not copy:return j
                        return j+(3000 if j>0 else -3000)
                    return {tuple(sorted(rename(i) for i in row if i!=-t)) for row in rows if t not in row}
                a=side(p,False)
                b=side(-p,True)
                def measure(S):return solve(tuple(sorted(S)))<<(len(B)-len(scope(S)))
                na,nb=measure(a),measure(b)
                common=measure(a|b) if na and nb else 0
                assert 0<=common<=min(na,nb)
                return na+nb-common
        if not cnt[pivot]:
            links=defaultdict(set)
            for r in rows:
                for t in r:
                    if t<=-offset and -t not in cnt:
                        links[-t].add(tuple(i for i in r if i!=t))
            twins=sorted(i for i in links if links[i]==links[pivot])
            if len(twins)>1:
                w['twins']+=len(twins)-1
                return branch([-j for j in twins])+((1<<len(twins))-1)*branch(twins)
        return branch([pivot])+branch([-pivot])
    try:return solve(rows)<<(len(V)-len(scope(rows)))
    finally:component.cache_clear()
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
    run(True)
