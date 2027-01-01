from collections import Counter,defaultdict
from itertools import product
from math import prod
from order_blocks import Work
from repair_rules import valid,scope,toggle,labels,holds
from repair_index import partition,compile_part
from repair_frontier import options,Frontier
from repair_cover import leq
from price_pruning import TRUE
from caller_projection import eliminate
from preference_cores import simplify_units
from data647 import data

unit=(((0,0,0),()),)
def pareto(choices):
    return tuple(sorted((k,m) for k,m in choices if not any(a!=k and leq(a,k) for a,b in choices)))
def merge(left,right,w):
    w.charge('combinations',len(left)*len(right))
    assert len(left)*len(right)<=32
    return pareto([(tuple(a+b for a,b in zip(k,q)),tuple(sorted(m+n))) for k,m in left for q,n in right])

def project(V,F,bits,w):
    fixed,rows=simplify_units(F,w)
    assert not set(bits)&set(map(abs,fixed))
    rest,R,archive=eliminate(V-set(bits)-set(map(abs,fixed)),rows,w,1000000)
    assert not rest
    return R,archive,fixed

def expand(part,ix,w):
    V=set().union(*(scope(r) for r in part.rows+part.guards+list(part.callers.values())+[r for _,r,_ in part.chunks]))
    bits=sorted(ix.feasible_bits|ix.price_bits)
    if len(bits)>14:raise OverflowError('local support')
    R,archive,fixed=project(V,part.rows,bits,w)
    costs=Counter()
    witnesses={}
    lookup=[]
    for m in range(1<<len(bits)):
        w.charge('local',1,200000)
        x={i:bool(m>>j&1) for j,i in enumerate(bits)}
        if not valid(x,R):
            lookup.append(None)
            continue
        out=pareto([((len(S),len(P),n),tuple(sorted(S))) for S,P,n in options(ix,x,w,True)])
        if out not in costs:
            z=dict(x)
            z.update({abs(t):t>0 for t in fixed})
            for i,rows in reversed(archive):
                w.charge('reverse',1+len(rows))
                z[i]=False
                z[i]=not valid(z,rows)
            assert set(z)==V and valid(z,part.rows)
            for k,S in out:
                w.charge("check",len(part.rows)+len(part.chunks)+len(part.callers)+len(V))
                y=toggle(z,S)
                assert valid(y,part.rows+part.guards) and labels(y,part.callers)==labels(z,part.callers)
                delta=[(p,n) for p,r,n in part.chunks if all(holds(y,t) for t in r)!=all(holds(z,t) for t in r)]
                assert (len(S),len({p for p,n in delta}),sum(n for p,n in delta))==k
            witnesses[out]=m
        costs[out]+=1
        lookup.append(out)
    return bits,costs,witnesses,lookup,len(R)

def key(out):return tuple(sorted(m for k,m in out))
def profile(counts):
    return len(counts),len({key(k) for k in counts}),len({tuple(sorted({z for z,m in k})) for k in counts})

def combine(V,F,G,D,K,w):
    parts=partition(F,G,D,K,w)
    assert parts is not None
    used=set()
    classes=[]
    hist=Counter({unit:1})
    frequency=Counter(p for part in parts for p in {p for p,r,n in part.chunks})
    shared={p for p,f in frequency.items() if f>1}
    for part in parts:
        ix=compile_part(part,shared,w)
        paths=ix.paths
        assert not paths&used
        used.update(paths)
        block=expand(part,ix,w)
        classes.append(block)
        merged=Counter()
        for z,n in hist.items():
            for t,m in block[1].items():
                v=merge(z,t,w)
                w.charge('pair',1,200000)
                merged[v]+=n*m
        hist=merged
    return hist,classes

def bitmap(V,F,bits,w):
    assert len(bits)<=19 and len(bits)==len(set(bits))
    R,_,_=project(V,F,bits,w)
    size=1<<len(bits)
    mask=(1<<size)-1
    table={TRUE:mask,-TRUE:0}
    for j,i in enumerate(bits):
        u=1<<j
        value=((1<<u)-1)<<u
        while 2*u<size:
            value|=value<<(2*u)
            u*=2
        table[i]=value
        table[-i]=mask^value
    keep=mask
    for r in R:
        w.charge('word',len(r)*((size+63)//64))
        val=0
        for t in r:val|=table[t]
        keep&=val
    return keep.to_bytes((size+7)//8,'little'),len(R)

def direct(V,F,classes,w):
    raw,R=bitmap(V,F,[i for b,*_ in classes for i in b],w)
    count=Counter()
    for j,byte in enumerate(raw):
        while byte:
            k=byte&-byte
            byte-=k
            v=8*j+k.bit_length()-1
            pieces=[]
            for b,_,_,tab,_ in classes:
                z=tab[v&(len(tab)-1)]
                assert z is not None
                pieces.append(z)
                v>>=len(b)
            assert not v
            count[tuple(pieces)]+=1
            w.charge("direct",1)
            if len(count)>200000:raise OverflowError("classes")
    hist=Counter()
    for zs,n in count.items():
        out=unit
        for z in zs:out=merge(out,z,w)
        hist[out]+=n
    return hist,R

if __name__=='__main__':
    for p,V,F,G,D,chunks in data():
        K=[(path,(r,g),b) for path,j,r,g,b,_ in chunks]
        w,d=Work(),Work()
        hist,C=combine(V,F,G,D,K,w)
        print("local",p,[(len(b),sum(c.values()),profile(c),r) for b,c,m,t,r in C])
        compare,R=direct(V,F,C,d)
        assert hist==compare
        print("spectrum",p,profile(hist),sum(hist.values()),max(hist.values()),R,prod(len(c) for b,c,m,t,r in C),dict(w),dict(d))
        if p[0]==16:
            b,c,examples,tab,_=C[0]
            for out,n in c.items():
                if n>=2 and len(out)>1:
                    ids=[i for i,v in enumerate(tab) if v==out]
                    print('collision',p,b,out,n,ids[:2])
                    break
