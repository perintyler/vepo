from core632 import *
from order632 import peel
from itertools import product
def hit(left,right,key,W,o,x,y,program,diag):
    U=union(o)
    M=peel(diag,U)
    work=Work()
    rep={t:min(j for j in key if key[j]==t) for t in o}
    sets=[[634,635,913,916],[600,601,608,614],[232,233,256,596,597,1723]]
    @cache
    def step(m):
        if not m:return 0
        w=Work()
        work.charge("calls",1,1000)
        blockedset=blocked(diag,U^m,w)&m
        work.charge("cross",w["cross"])
        return blockedset
    def schedule(m):
        order=[]
        while m:
            rest=step(m)
            if rest==m:break
            order.append([rep[t] for t in bits(m^rest)])
            m=rest
        return m,order
    results=set()
    try:
        for labels in product(*sets):
            observed=union(key[j] for j in labels)
            leftover,order=schedule(M&~observed)
            if not leftover:
                print("solution",labels,order)
                return
            results.add(leftover)
        print("failed",len(results))
        for res in sorted(results,key=int.bit_count)[:3]:print('missing',[rep[t] for t in bits(res)])
    finally:print(dict(work))
if __name__=="__main__":hit(*findings())
