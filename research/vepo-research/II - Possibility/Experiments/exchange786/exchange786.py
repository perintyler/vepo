from envelope783 import *
from effect_consensus import bounded
from effect_prices import witness
from pathlib import Path
import sys,ast

# score, signed price, count, intersection, union, one selected assignment, scalar count
def union(x,y):
    if x is None or x[0]>y[0]:return y
    if x[0]<y[0]:return x
    t=bounded(x[6]+y[6])
    if x[1]!=y[1]:return (x if x[1]<y[1] else y)[:6]+(t,)
    return x[0],x[1],bounded(x[2]+y[2]),x[3]&y[3],x[4]|y[4],x[5],t

def face(layer,a,b,sign,w):
    bits=layer.bits
    bounded(a*layer.total*len(layer.prices)+b*sum(layer.prices))
    c=layer.index.circuit
    def children(p):
        op,x,y,_=c.proofs[p]
        yield x.proof
        if op!='lit':yield y.proof
    fan=Counter(i for p in layer.needed for i in children(p))
    tables={0:{0:(0,0,1,0,0,0,1)}}
    for p in c.live:
        if p not in layer.needed:continue
        w.charge('live',1)
        op,x,y,base=c.proofs[p]
        table=tables[p]={}
        for j in layer.needed[p]:
            w.charge('states',1,2000000)
            if op=='lit':
                v,k,m,i,l,o,t=tables[x.proof][j]
                r=bits.get(y,0)
                table[j]=v+a*layer.loss[y]+b*layer.cost[y],k+sign*layer.cost[y],m,i|r,l|r,o|r,t
            elif op=='add':
                best=None
                for e in (x,y):
                    u=tables.get(e.proof,{}).get(j+base-e.shift)
                    if u:best=union(best,u)
                table[j]=best
            else:
                best=None
                for k,_,_ in c._blocks(x,y,j+base,w):
                    u=tables[x.proof][k-x.shift]
                    v=tables[y.proof][j+base-k-y.shift]
                    if best and u[0]+v[0]>best[0]:continue
                    pt=(u[0]+v[0],u[1]+v[1],bounded(u[2]*v[2]),u[3]|v[3],u[4]|v[4],
                        u[5]|v[5],bounded(u[6]*v[6]))
                    best=union(best,pt)
                table[j]=best
        for q in children(p):
            fan[q]-=1
            if q and not fan[q]:tables.pop(q,None)
    value,bill,m,must,may,one,t=tables[c.root.proof][layer.distance-c.root.shift]
    bill*=sign
    assert (value-b*bill)%a==0
    pt=bill+layer.fixed,(value-b*bill)//a
    z=layer.index
    fixed={i if must&r else -i for i,r in bits.items() if not (may^must)&r}
    x=z._expand({i if one&r else -i for i,r in bits.items()})
    assert layer.score(x)==pt[::-1]
    fixed=set(map(abs,fixed))
    free={j for j,s in z.signs.items() if abs(s) not in fixed}
    assert m<=2**(may^must).bit_count()
    return pt,m,t,x,free,(may^must).bit_count()

