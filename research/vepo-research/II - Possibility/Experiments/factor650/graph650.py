from local650 import *
from preference_cores import simplify_units
from math import prod

def pieces(F,G,D,K,w):
    state=simplify_units(F,w)
    if state is None:return None
    fixed,C=state
    fixed.add(TRUE)
    guards=[]
    for g in G:
        if fixed.isdisjoint(g):
            r=tuple(t for t in g if -t not in fixed)
            if not r:return None
            guards.append(r)
    def reduce(r):
        return () if any(-t in fixed for t in r) else tuple(t for t in r if t not in fixed)
    obs={j:reduce(r) for j,r in D.items()}
    chunks=[(p,reduce(r),n) for p,r,n in K]
    parent={}
    def root(i):
        while parent[i]!=i:
            parent[i]=parent[parent[i]]
            i=parent[i]
        return i
    for r in [*C,*guards,*obs.values(),*(r for p,r,n in chunks)]:
        w.charge('merge',len(r),2000000)
        for t in r:
            i=abs(t)
            parent.setdefault(i,i)
            a,b=root(i),root(abs(r[0]))
            parent[max(a,b)]=min(a,b)
    def key(r):return root(abs(r[0])) if r else None
    parts={key(g):(set(),[],[],{},[]) for g in guards}
    for i in parent:
        if root(i) in parts:parts[root(i)][0].add(i)
    for r in C:
        if key(r) in parts:parts[key(r)][1].append(r)
    for g in guards:parts[key(g)][2].append(g)
    for j,r in obs.items():
        if key(r) in parts:parts[key(r)][3][j]=r
    for p,r,n in chunks:
        if key(r) in parts:parts[key(r)][4].append((p,r,n))
    paths=[{p for p,r,n in k} for v,c,g,d,k in parts.values()]
    count=Counter(p for P in paths for p in P)
    shared={p for p,f in count.items() if f>1}
    return [(*part,P,hybrid(*part[1:],w,shared&P)) for part,P in zip(parts.values(),paths,strict=True)]

class Node:
    def __init__(self,count=0):
        self.ways=count
        self.arcs=[]

def select(node,index):
    if index<0 or index>=node.ways:raise IndexError(index)
    out=set()
    while node.arcs:
        for prev,M in node.arcs:
            if index<prev.ways:
                out.update(M)
                node=prev
                break
            index-=prev.ways
        else:raise AssertionError()
    return frozenset(out)

def choose(part,x,w):
    V,C,G,D,K,P,plan=part
    z={i:x[i] for i in V}
    bad=tuple(g for g in G if not valid(z,[g]))
    seen=labels(z,D)
    for M in sorted(plan.get(bad,()),key=lambda h:(len(h),sorted(h))):
        w.charge('candidate',len(V)+len(C)+len(G)+len(D)+len(K))
        y=toggle(z,M)
        if not valid(y,C+G) or labels(y,D)!=seen:continue
        delta=[(p,n) for p,r,n in K if all(holds(z,t) for t in r)!=all(holds(y,t) for t in r)]
        yield M,frozenset(p for p,n in delta),sum(n for p,n in delta)

def solve(parts,x,w):
    if parts is None:return {}
    last={p:j for j,part in enumerate(parts) for p in part[-2]}
    prev={frozenset():{(0,0,0):Node(1)}}
    for j,part in enumerate(parts):
        choices=list(choose(part,x,w))
        following=defaultdict(dict)
        for paid,store in prev.items():
            for M,P,n in choices:
                active=P|paid
                boundary=frozenset(p for p in active if last[p]>j)
                closed=len(active)-len(boundary)
                for (a,b,c),node in store.items():
                    w.charge('arcs',1,400000)
                    w.charge('cells',len(boundary)+len(M)+1,2000000)
                    key=a+len(M),b+closed,c+n
                    if key not in following[boundary]:
                        w.charge('nodes',1,150000)
                        following[boundary][key]=Node()
                    ptr=following[boundary][key]
                    ptr.arcs.append((node,M))
                    ptr.ways+=node.ways
        for paid,options in following.items():
            w.charge('filter',len(options)**2)
            following[paid]={key:v for key,v in options.items() if not any(t!=key and ok(t,key) for t in options)}
            w['boundary']=max(w['boundary'],len(paid))
        prev=following
        w['peak']=max(w['peak'],len(prev))
        if not prev:return {}
    return prev[frozenset()]
if __name__=='__main__':
    from data647 import data
    for p,V,F,G,D,chunks in data():
        K=[(path,(r,g),b) for path,j,r,g,b,_ in chunks]
        w=Work()
        try:
            parts=pieces(F,G,D,K,w)
            print('parts',p,[(len(v),len(c),len(g),len(d),len(k),len(P),len(plan),sum(map(len,plan.values())),max(map(len,plan.values()))) for v,c,g,d,k,P,plan in parts])
            print('bound',p,prod(max(map(len,plan.values())) for *_,plan in parts))
        except OverflowError as e:print('unknown',p,e)
        print('work',p,dict(w))
