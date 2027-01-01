from cross927 import *
from route_components import reachable
from pivot926 import check,src,prepare,components,contexts,Budget,json
from random import Random
from collections import Counter

def subsets(bits):
    for mask in range(1<<len(bits)):
        yield {i for j,i in enumerate(sorted(bits)) if mask>>j&1}

def verify(bits,local,weights,cap,real=False):
    w=Budget()
    w.charge('live',128)
    h,cross=supports(bits,local,weights,cap,w)
    rows=distribute(h,cross,w)
    ext=set().union(*(t for r,a,t in local))
    def legal(state):
        w.charge('legal',len(local))
        return all(not r<=state or (a|t)&state for r,a,t in local)
    d=Counter()
    for outside in subsets(ext):
        if not real:previous=reachable(sorted(bits),local,outside,weights,cap,w)[0]
        for idx,target in enumerate(subsets(bits)):
            d['all']+=1
            taken=target|outside
            if not legal(taken):continue
            d['legal']+=1
            if real:
                optimum,n,_=check(bits,weights,local,target,outside)
                w.charge('choices',n*(len(local)+len(bits)))
                ok=optimum<=cap
            else:ok=idx in previous
            path=steps(bits,taken,h,cross)
            assert ok==(path is not None)==all(any((abs(t) in taken)==(t>0) for t in row) for row in rows)
            d['reached']+=ok
            if not ok:continue
            cur=outside.copy()
            for step in path:
                assert step and not cur&step and sum(weights[i] for i in step)<=cap
                cur|=step
                assert legal(cur)
            assert cur==taken
    return dict(d,cap=cap,nodes=w['nodes'],rows=rows,supports=[(sorted(p),sorted(q)) for p,q in cross],work=w)

def main():
    rng=Random(927)
    d=Counter()
    for case in range(500):
        n=rng.randint(2,7)
        bits=set(range(1,n+1))
        weights={i:rng.randint(1,3) for i in bits}
        cap=sum(weights.values())-max(weights.values())+rng.randrange(3)
        local=[]
        for _ in range(rng.randrange(14)):
            order=rng.sample(sorted(bits),n)
            k=rng.randint(1,min(3,n-1))
            local.append((set(order[:k]),set(order[k:k+rng.randint(1,3)]),{i for i in [8,9] if rng.randrange(5)==0}))
        r=verify(bits,local,weights,cap)
        for k in ['all','legal','reached','nodes']:d[k]+=r[k]
    print(json.dumps(d,sort_keys=True))
    z,f=src('both')
    w=Budget()
    a,b,k,g,rules,weights=prepare(z,f,w)
    for bits in components(weights,rules,w):
        if sum(weights[i] for i in bits)<=k:continue
        for local in contexts(bits,rules,w):
            for cap in [114,115]:
                print(json.dumps(verify(bits,local,weights,cap,True),sort_keys=True))
if __name__=='__main__':main()
