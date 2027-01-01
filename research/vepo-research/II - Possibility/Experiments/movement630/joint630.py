from data629 import *
from guarded_reach import Diagram
from ordinal_diagram import min_fill
from caller_diagrams import inverter
def orders(U,F,w):
    G={v:set() for v in bits(U)}
    for e in F:
        for v in bits(e):G[v].update(bits(e^v))
    order,width=min_fill(G,w)
    print('width',max(width),dict(w))
    tree=defaultdict(list)
    idx={v:i for i,v in enumerate(order)}
    for v in order:
        r=G.pop(v)
        tree[min(r,key=idx.get) if r else None].append(v)
        for y in r:G[y]=(G[y]|r)-{y,v}
    def visit(v):
        if v:yield v
        for b in tree[v]:yield from visit(b)
    path=list(visit(None))
    assert set(path)==set(order) and len(path)==len(order)
    return {'tree':path,'number':list(bits(U)),'reverse':order[::-1],'fill':order}
def bdd(F,O,W,w):
    d=Diagram(len(O))
    inv=inverter(d)
    def build(i,E):
        rank={t:j for j,t in enumerate(O,1)}
        B=defaultdict(list)
        for e in E:
            order=sorted((rank[b] for b in bits(e)),reverse=True)
            u=0
            for j in order:u=d.make(j,1,u)
            B[order[-1]].append(u)
        u=1
        for j in range(len(O),0,-1):
            v=1
            for t in B[j]:v=d.apply(v,t)
            u=d.apply(u,v)
        return u
    @cache
    def convert(i,u):
        if not u or i>len(O):return u
        w.charge('convert',1,200000)
        k,l,h=d.nodes[u]
        if k>i:return d.make(i,0,convert(i+1,u))
        return d.make(i,d.apply(convert(i+1,l),inv(h)),convert(i+1,h))
    @cache
    def summary(u):
        if u<2:return (1,0,1) if u else (0,-10000000,0)
        i,l,h=d.nodes[u]
        assert all(v==0 or d.nodes[v][0]==i+1 for v in (l,h))
        n,a,r=summary(l)
        m,b,s=summary(h)
        b+=W[O[i-1]]
        return n+m,max(a,b),r*(a>=b)+s*(b>=a)
    try:
        root=build(1,F)
        w['initial']=len(d.nodes)
        w['first_apply']=len(d.ops)
        d.ops.clear()
        root=convert(1,root)
        assert d.nodes[root][0]==1
        result=summary(root)
        w['reachable']=summary.cache_info().currsize
        return d,root,result
    finally:
        w.update(nodes=len(d.nodes),apply=len(d.ops))
        for f in [convert,inv,summary]:f.cache_clear()

from itertools import product
def paired(left,right):
    pair={i:(x,right.label[i]) for i,x in left.label.items()}
    groups={}
    key={i:groups.setdefault(t,1<<len(groups)) for i,t in pair.items()}
    W=Counter(key.values())
    def expand(z):
        tab=defaultdict(set)
        for j,b in z.label.items():tab[b].add(key[j])
        F=[]
        for e in z.F:
            copies=[sorted(tab[b]) for b in bits(e)]
            assert len(F)+prod(map(len,copies))<=100000
            F.extend(map(union,product(*copies)))
        assert sum(x.bit_count() for x in F)<=1000000
        return tuple(sorted(F))
    A,B=expand(left),expand(right)
    print('meet',len(W),len(A),len(B))
    return key,W,A,B
def both(W,A,B,mode='tree'):
    order=orders(union(W),tuple(sorted(set(A)|set(B))),Work())[mode]
    out=[]
    for F in [A,B]:
        w=Work()
        try:
            d,u,r=bdd(F,order,W,w)
            print('frontier',mode,r)
            out.append((d,u))
        finally:print('build',dict(w))
    return order,*out
def simultaneous(o,x,y,W,w):
    d,u=x
    e,v=y
    @cache
    def joint(i,a,b):
        if not a or not b:return (0,0)
        if i==len(o):return (1,1)
        w.charge('states',1,200000)
        j,l,h=d.nodes[a]
        k,s,t=e.nodes[b]
        assert j==k==i+1
        n,p=joint(i+1,l,s)
        m,q=joint(i+1,h,t)
        return n+m,p+q+joint(i+1,h,s)[1]
    try:return joint(0,u,v)
    finally:joint.cache_clear()
def real():
    left,right=map(Data,["base","ground"])
    key,W,A,B=paired(left,right)
    return left,right,key,W,A,B
if __name__=='__main__':
    left,right,key,W,A,B=real()
    for typ in ['tree','reverse','number']:
        w=Work()
        try:
            o,x,y=both(W,A,B,typ)
            print("pair",typ,simultaneous(o,x,y,W,w))
        except OverflowError as exc:print('limit',typ,str(exc))
        finally:print("product",dict(w))
