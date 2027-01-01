from segments394 import *
from pools391 import pools,units,product
def required(R,H,a,b,w):
    groups=set()
    def fresh(x):return (abs(x)in a)!=(x>0)and (abs(x)in b)!=(x>0)
    for h in H:
        if not h<=a^b:continue
        forced=None
        for bits in product([-1,1],repeat=len(h)):
            row={x*s for x,s in zip(sorted(h),bits)}
            if {x for x in row if x>0} in [h&a,h&b]:continue
            F=units(R,row,w)
            if F is None:continue
            forced=F if forced is None else forced&F
        assert forced is not None
        groups.update(frozenset([abs(x)])for x in forced if fresh(x))
        for path,G in pools(R,h,w):
            sides={((abs(x)in a)==(x>0)) for x in path}
            if len(sides)==1 and all(fresh(x)for x in G):groups.add(frozenset(map(abs,G)))
    return sorted(groups,key=lambda r:(len(r),sorted(r)))
def pack(groups,weights):
    occupied=set();cost=0
    for g in groups:
        if not g&occupied:
            cost+=min(weights[v]for v in g)
            occupied.update(g)
    return cost,occupied
if __name__=='__main__':
    for V,R,H,W,a,b,k in cases():
        w=Work();G=required(R,H,a,b,w)
        print('cuts',k,list(map(sorted,G)),pack(G,W)[0],w)
