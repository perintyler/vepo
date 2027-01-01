from bracket772 import double
from median770 import *
from collections import defaultdict

def steps(c,p,j,need,w):
    op,x,y,base=c.proofs[p]
    if op=='lit':
        yield (x.proof,j),None,y
    elif op=='add':
        for e in (x,y):
            k=j+base-e.shift
            if k>=0 and (need.get(e.proof,0)>>k)&1:
                yield (e.proof,k),None,0
    else:
        lo=max(0,j+1-len(c.values[y.gate]))
        hi=min(j+1,len(c.values[x.gate]))
        w.charge('trials',hi-lo)
        left=need[x.proof]
        right=need[y.proof]
        for k in range(lo,hi):
            if (left>>k)&1 and (right>>(j-k))&1:
                yield (x.proof,k),(y.proof,j-k),0

def limits(c,root,cost,need,limit,w):
    m={0:{0:0}}
    def val(x):return m[x[0]][x[1]] if x else 0
    for p in c.live:
        if p not in need:continue
        if p%128==0:memory()
        m[p]={j:min(val(x)+val(y)+cost[s] for x,y,s in steps(c,p,j,need,w))
              for j in members(need[p])}
    assert val(root)<=limit
    allowed=defaultdict(dict)
    allowed[root[0]][root[1]]=limit
    def offer(x,v):
        if x and x[0] and v>=val(x):
            out=allowed[x[0]]
            if x[1] not in out:w.charge('retained',1,2000000)
            if v>out.get(x[1],-1):out[x[1]]=v
    for p in reversed(c.live):
        if p%128==0:memory()
        for j,U in allowed.get(p,{}).items():
            for x,y,s in steps(c,p,j,need,w):
                offer(x,U-cost[s]-val(y))
                offer(y,U-cost[s]-val(x))
        m.pop(p,None)
    return allowed

single=[(0,0,1,None)]
def exact(z,d,counts,prices,L,H0,a,b,w,prune=True):
    c=z.circuit
    n=z.counts[d]
    B,H=Counter(),Counter()
    for j,s in z.signs.items():
        B[s]+=prices[j]
        H[s]+=n-counts[j]
        H[-s]+=counts[j]
    required=sum(prices[j] for j in z.on)
    cap=L-required
    assert cap>=0
    cost=Counter({s:a*H[s]+b*B[s] for s in H})
    root=c.root.proof,d-c.root.shift
    if not root[0]:return z._expand(set()),0,required,1
    need,fan=demands(c,d,w)
    need[0]=1
    allowed=limits(c,root,cost,need,a*H0+b*cap,w) if prune else None
    fronts={0:{0:single}}
    def fetch(x):
        return fronts.get(x[0],{}).get(x[1],()) if x else single
    for p in c.live:
        if p not in need:continue
        if p%128==0:memory()
        out={}
        fronts[p]=out
        degrees=allowed.pop(p,{}) if prune else dict.fromkeys(members(need[p]),None)
        for j,U in degrees.items():
            best={}
            for x,y,s in steps(c,p,j,need,w):
                left,right=fetch(x),fetch(y)
                w.charge('products',len(left)*len(right),2000000)
                for g,h,r,t in left:
                    for k,l,q,u in right:
                        price=g+k+B[s]
                        loss=h+l+H[s]
                        if price>cap or loss>H0 or U is not None and a*loss+b*price>U:continue
                        if price in best:
                            prev,num,trace=best[price]
                            if prev<loss:continue
                            if prev==loss:
                                best[price]=prev,num+r*q,trace
                                continue
                        elif len(best)>=80000:raise OverflowError('join')
                        best[price]=loss,r*q,(t,u,s)
            row=[]
            for g in sorted(best):
                h,r,t=best[g]
                if not row or h<row[-1][1]:
                    w.charge("front",1,250000)
                    row.append((g,h,r,t))
            w['width']=max(w['width'],len(row))
            if row:out[j]=row
        op,x,y,_=c.proofs[p]
        for e in [x] if op=='lit' else [x,y]:
            if e.proof:
                fan[e.proof]-=1
                if not fan[e.proof]:fronts.pop(e.proof,None)
    g,h,r,t=fetch(root)[-1]
    signs=set()
    todo=[t]
    while todo:
        v=todo.pop()
        if v:
            t,u,s=v
            todo.extend([t,u])
            if s:signs.add(s)
    result=z._expand(signs)
    assert sum(prices[j] for j in result)==g+required
    assert sum(n-v if j in result else v for j,v in enumerate(counts))==h
    return result,h,g+required,r

if __name__=='__main__':
    args,z,d,counts,prices,L,_,_=double()
    lines=(Path(__file__).parent.parent/'bracket772/scope.log').read_text().splitlines()
    a,b,M=map(int,next(s for s in lines if s.startswith("oracle 6 ")).split()[2:5])
    inc=int(lines[-1].split()[2])
    for prune in [True,False]:
        gc.collect()
        w=Budget()
        try:
            x,h,g,r=exact(z,d,counts,prices,L,inc,a,b,w,prune)
            assert M<=a*h+b*g
            f,k=z.address(x,w)
            assert f==d and z.select(f,k,w)==x
            bill,old,new,ctrl=witness(*args,x,d)
            assert bill[1]==g
            print('ok',prune,h/z.counts[d],bill,r,dict(w))
            print('solution',prune,h,k,sorted(x),dict(ctrl))
        except OverflowError as e:print('unknown',prune,str(e),dict(w))
