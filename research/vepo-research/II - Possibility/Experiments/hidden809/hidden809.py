from collections import Counter
from pathlib import Path
import gc,json
from itertools import product
from effect_spectrum import Budget,formula
from nearest_reduce import reduce_formula, graded_order, Infeasible
from scope719 import cases

E=Path(__file__).parent
INF=10**9

def cells(k,w):
    w['max']=max(w['max'],k)
    if k>16:raise OverflowError("arity")
    n=1<<k
    w.charge("cells809",n,2000000)
    return n

def local(args,active,ids,clauses,w):
    rows,pay,flags=formula(*args,w)
    index={j:i for i,j in flags.items()}
    extra={frozenset([i if j in active else -i]) for i,j in flags.items() if j not in ids}
    for i,s,j,t in clauses:
        extra.add(frozenset([index[i]*(-1 if s else 1),index[j]*(-1 if t else 1)]))
    simple,visible,fixed,expand=reduce_formula(rows|extra,set(flags),w)
    cost=Counter(expand[i] for i in pay if i in expand)
    offset=len(pay&fixed)
    seq=graded_order(simple,visible,expand,w)
    level={i:j for j,i in enumerate(seq) if i not in visible}
    buckets={i:[] for i in level}
    residual=[]
    def put(scope,tab):
        nonlocal offset
        w.charge("live",1,200000)
        if min(tab)>=INF:raise Infeasible("empty")
        if min(tab)==max(tab):
            offset+=tab[0]
            return
        i=min((x for x in scope if x in level),key=level.get,default=None)
        if i is None:residual.append((scope,tab))
        else:buckets[i].append((scope,tab))
    for c in sorted(map(sorted,simple)):
        scope=sorted(map(abs,c))
        tab=[0]*cells(len(c),w)
        tab[sum(1<<j for j,i in enumerate(scope) if -i in c)]=INF
        put(scope,tab)
    for i,parts in buckets.items():
        scope=sorted({j for vs,_ in parts for j in vs if j!=i})
        n=cells(1+len(scope),w)
        full=[i]+scope
        remap=[([full.index(x) for x in vs],v) for vs,v in parts]
        w.charge("lookups",n*(1+sum(1+len(vs) for vs,_ in parts)))
        tab=[INF]*(n//2)
        for m in range(n):
            val=cost[i if m&1 else -i]
            for vs,t in remap:
                val+=t[sum(((m>>x)&1)<<j for j,x in enumerate(vs))]
                if val>=INF:break
            tab[m//2]=min(tab[m//2],val)
        put(scope,tab)
    for i in sorted(visible):
        cells(1,w)
        put([i],[cost[-i],cost[i]])
    signs={j:expand[i] for i,j in flags.items() if i in expand}
    assert {abs(s) for s in signs.values()}==visible
    on={j for i,j in flags.items() if i in fixed}
    return offset,on,signs,residual

def evaluate(obj,active):
    offset,on,signs,terms=obj
    if active-signs.keys()!=on:return INF
    chosen={s if j in active else -s for j,s in signs.items()}
    if any(-s in chosen for s in chosen):return INF
    v=offset
    for vs,t in terms:
        v+=t[sum(1<<k for k,i in enumerate(vs) if i in chosen)]
    return min(INF,v)

