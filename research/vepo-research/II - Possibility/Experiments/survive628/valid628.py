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
    return tuple(sorted(out)),Counter(alias.values()),alias

from itertools import product
import normal613
from complete628 import solve
from contextlib import redirect_stdout
from io import StringIO
def trial(V,C,D,limit,verbose):
    w=Work()
    Q,A=project(V,C,D,w,False,limit)
    Y={offset+j for j in D}
    Q,W,alias=merge(Q,Y)
    H={abs(t) for row in Q for t in row if abs(t)<offset}
    L,A=project(H,Q,{},w,False,1000000)
    assert not w["left"] and all(t<=-offset for row in L for t in row)
    stats=Counter()
    for row in L:stats[len(row)]+=prod(W[-t] for t in row)
    assert sum(stats.values())<=30000
    back=defaultdict(list)
    for t,i in alias.items():back[i].append(-t)
    full=tuple(sorted({tuple(sorted(a)) for r in L for a in product(*(back[-t] for t in r))}))
    assert len(full)==sum(stats.values())
    val=counter(L,set(W),w,W)
    if verbose:print("new",limit,stats,val,dict(w))
    v=Work()
    assert normal613.counter(full,Y,v)==val
    if verbose:print("expanded",len(full),sha256(repr(full).encode()).hexdigest(),dict(v))
    return val
if __name__=="__main__":
    rnd=Random(628)
    for i in range(200):
        V=list(range(1,7))
        def sign(t):return rnd.choice([-t,t])
        C=[tuple(sign(k) for k in rnd.sample(V,3)) for _ in range(10)]
        C=[r for r in C if max(r)>0]
        D={j:(sign(rnd.choice(V)),sign(rnd.choice(V))) for j in range(6)}
        if i%2:D[5]=D[3]
        S=set()
        for x in product(*[(j,-j) for j in V]):
            if all(set(x).intersection(r) for r in C):
                S.add(sum(1<<j for j,r in D.items() if set(r)<=set(x)))
        cnt=sum(any(a&b==a for b in S) for a in range(64))
        assert trial(V,C,D,i%7,False)==cnt
        Q,A=project(V,C,D,Work(),True,i%7)
        with redirect_stdout(StringIO()):
            assert solve(Q,{offset+j for j in D},1)==len(S)
    print('exhaustive',200)
    try:
        assert trial(*inputs628('ground'),100,True)==int([l.split()[1] for l in Path(__file__).with_name("twins.log").read_text().splitlines() if l.startswith("count ")][-1])
    except OverflowError as exc:print('limit',exc)
