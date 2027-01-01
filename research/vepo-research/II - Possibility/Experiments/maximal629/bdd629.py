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
    return {'number':list(bits(U)),'reverse':order[::-1],'fill':order}
def bdd(F,O,W,w):
    d=Diagram(len(O))
    inv=inverter(d)
    @cache
    def build(i,E):
        if not E:return 1
        if E[0]==0:return 0
        w.charge('states',1,200000)
        w.charge('cells',len(E),2000000)
        b=O[i-1]
        if all(not r&b for r in E):return build(i+1,E)
        l=build(i+1,tuple(r for r in E if not r&b))
        h=build(i+1,tuple(sorted({r&~b for r in E})))
        return d.make(i,l,h)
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
        build.cache_clear()
        root=convert(1,root)
        assert d.nodes[root][0]==1
        result=summary(root)
        w['reachable']=summary.cache_info().currsize
        return result
    finally:
        w.update(nodes=len(d.nodes),apply=len(d.ops))
        for f in [build,convert,inv,summary]:f.cache_clear()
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
