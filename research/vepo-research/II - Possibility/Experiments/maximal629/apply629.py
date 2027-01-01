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
        return result
    finally:
        w.update(nodes=len(d.nodes),apply=len(d.ops))
        for f in [convert,inv,summary]:f.cache_clear()
def batch(U,F,W):
    for typ,O in orders(U,F,Work()).items():
        w=Work()
        try:print("result",typ,bdd(F,O,W,w))
        except OverflowError as exc:print("limit",typ,str(exc))
        finally:print(dict(w))
if __name__=="__main__":
    for name in ["base","ground"]:
        z=Data(name)
        batch(z.U,z.F,z.W)
