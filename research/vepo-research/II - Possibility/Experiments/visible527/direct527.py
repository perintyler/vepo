from legal_faces import quotient,partition,relation,REFS,read_snapshot
from attachment_check import SOURCE,ROOT,modules
from visit_route import targets
from spelling_cost import Work,bits,subsets
from guarded_reach import Diagram,digit
from collections import defaultdict,Counter
from functools import cache
from random import Random

def recover(w):
    old,new=map(read_snapshot,REFS)
    paths=sorted(old.keys()|new.keys())
    flags=[p for p in paths if old.get(p,b'')!=new.get(p,b'')]
    index={p:i+1 for i,p in enumerate(flags)}
    streams=[[(-index[p],old.get(p,b'')),(index[p],new.get(p,b''))] if p in index else [(0,old[p])] for p in paths]
    C=relation(old,new,paths,streams,w)
    rep,r=quotient(set(index.values()),C,w)
    assert all(len(c)==2 for c in r)
    V=sorted(set(rep.values()))
    rank={i:j+1 for j,i in enumerate(V)}
    G=[(rank[-i],rank[j]) for i,j in r]
    which={p:rank[rep[i]] for p,i in index.items()}
    return old,new,paths,which,G

def structure(old,new,paths,which):
    arcs=defaultdict(list)
    for p in paths:
        choices=[]
        for D in (old,new):
            children=set()
            for opts in targets(p,D.get(p,b'')):
                q,=[q for q in opts if q in paths]
                children.add(q)
            choices.append(children)
        a,b=choices
        for q in sorted(a|b):
            g=0 if q in a&b else which[p]*(1 if q in b else -1)
            arcs[q].append((p,g))
    return arcs

def base(d,G):
    legal=1
    for i,j in G:
        r=d.apply(d.literal(-i),d.literal(j),True)
        legal=d.apply(legal,r)
    return legal

def visibility(d,paths,which,arcs,mode):
    @cache
    def active(p):
        if ROOT.fullmatch(p):return 1
        q=0
        for parent,g in arcs[p]:
            q=d.apply(q,d.apply(active(parent),d.literal(g)),True)
        return q
    vis=[0]*d.n
    for p,i in which.items():
        z=(1 if mode=='static' else active(p)) if SOURCE.fullmatch(p) else int(mode=='plus')
        vis[i-1]=d.apply(vis[i-1],z,True)
    return vis

def canonical(d,L,G,vis):
    q=L
    for i,t in enumerate(vis,1):
        ok=d.apply(t,d.literal(-i),True)
        for a,b in G:
            if b==i:ok=d.apply(ok,d.literal(a),True)
        q=d.apply(q,ok)
    return q

def size(d,q):
    @cache
    def rec(q):
        if q<2:return q
        i,l,h=d.nodes[q]
        return sum(rec(c)<<(d.nodes[c][0]-i-1) for c in [l,h])
    return rec(q)<<(d.nodes[q][0]-1),rec.cache_info().currsize

def projection(d,L,vis,w):
    @cache
    def neg(q):
        if q<2:return 1-q
        i,l,h=d.nodes[q]
        return d.make(i,neg(l),neg(h))
    def walk(q,i,obs):
        w.charge('part',1,400000)
        if not q:return
        if i==d.n:
            yield obs,q
            return
        yield from walk(d.apply(q,neg(vis[i])),i+1,obs)
        yield from walk(d.apply(q,vis[i]),i+1,obs|1<<i)
    @cache
    def keep(q,obs):
        w.charge('project',1,400000)
        if q<2:return q
        i,l,h=d.nodes[q]
        a,b=keep(l,obs&d.supports[l]),keep(h,obs&d.supports[h])
        return d.make(i,a,b) if digit(i)&obs else d.apply(a,b,True)
    count=0
    groups=[]
    for obs,q in walk(L,0,0):
        p=keep(q,obs&d.supports[q])
        n=size(d,p)[0]>>(d.n-obs.bit_count())
        count+=n
        groups.append((obs,size(d,q)[0],n))
    return count,groups

def value(d,q,x):
    while q>1:
        i,l,h=d.nodes[q]
        q=h if digit(i)&x else l
    return q

def least(x,G,mask):
    a=x&mask
    while True:
        old=a
        for i,j in G:
            if a&digit(i):a|=digit(j)
        if a==old:return a

def main():
    w=Work()
    old,new,paths,which,G=recover(w)
    arcs=structure(old,new,paths,which)
    n=max(which.values())
    cubes=partition(set(range(1,n+1)),[(-i,j) for i,j in G],w)
    print(n,len(G),len(cubes),len(which),sum(bool(SOURCE.fullmatch(p)) for p in which))
    for mode in ['static','plus','src']:
        d=Diagram(n)
        L=base(d,G)
        assert size(d,L)[0]==96018288871424
        v=visibility(d,paths,which,arcs,mode)
        z=canonical(d,L,G,v)
        print(mode,Counter(int(t<2)*t if t<2 else 2 for t in v),size(d,z),len(d.nodes),len(d.ops))
        a=Diagram(n)
        b,U=projection(a,base(a,G),visibility(a,paths,which,arcs,mode),w)
        assert b==size(d,z)[0]
        print('project',len(U),len(a.nodes),len(a.ops),[(m.bit_count(),s,t) for m,s,t in U[:8]])
        if mode!='src':continue
        def state(x):
            return {p:(new if p in which and digit(which[p])&x else old).get(p,b'') for p in paths}
        def obs(x):
            D=state(x)
            w.charge('bytes',sum(len(b) for p,b in D.items() if SOURCE.fullmatch(p)),30000000)
            return {p:D[p] for p in modules(D).values()}
        rng=Random(527)
        for k in range(3):
            x,f=rng.choice(cubes)
            x|=f&rng.getrandbits(n)
            if k<2:x=[0,(1<<n)-1][k]
            m=sum(digit(i) for i,t in enumerate(v,1) if value(d,t,x))
            y=least(x,G,m)
            assert value(d,z,y) and obs(x)==obs(y)
    print(dict(w))
if __name__=='__main__':main()
