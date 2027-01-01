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
    pivots=Counter()
    ids={}
    memo={}
    def signature(rows):
        z=0
        for r in rows:
            if r not in ids:
                w.charge('memo',len(r),2000000)
                ids[r]=len(ids)
            z|=1<<ids[r]
        return z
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
    def component(rows):
        key=signature(rows)
        if key not in memo:
            w.charge('memo',(key.bit_length()+63)//64,2000000)
            memo[key]=visit(rows)
        return memo[key]
    def visit(rows):
        w.charge('states',1,200000)
        w.charge('expanded',sum(map(len,rows)))
        B=scope(rows)
        cnt=Counter(t for r in rows for t in r)
        pivot=min(B or set(map(abs,cnt)),key=lambda i:(-cnt[i]-cnt[-i],i))
        pivots[pivot]+=1
        if w['states'] in (1000,1500,2500):
            print('current',len(B),len(rows),len(set(map(abs,cnt))-B),pivots.most_common(15))
            import sys
            stack=sys._getframe(1)
            while stack:
                if stack.f_code.co_name=='visit':
                    env=stack.f_locals
                    print('frame',len(env['B']),len(env['rows']),env['pivot'],env['cnt'][env['pivot']],env['cnt'][-env['pivot']])
                stack=stack.f_back
            if w['states']==2500:raise SystemExit()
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
                return branch([-j for j in twins])+((1<<len(twins))-1)*branch(twins)
        return branch([pivot])+branch([-pivot])
    try:return solve(rows)<<(len(V)-len(scope(rows)))
    finally:memo.clear()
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
