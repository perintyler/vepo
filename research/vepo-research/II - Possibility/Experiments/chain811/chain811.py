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

def chain(c,first):
    seq=sorted(c,key=abs)
    left=seq[0]
    rows=[]
    for right in seq[1:-1]:
        aux=first;first+=1
        rows.extend([(-left,aux),(-right,aux),(left,right,-aux)])
        left=aux
    rows.append((left,seq[-1]))
    return rows,first

def local(args,active,ids,clauses,w,mixed):
    rows,pay,flags=formula(*args,w)
    index={j:i for i,j in flags.items()}
    extra={frozenset([i if j in active else -i]) for i,j in flags.items() if j not in ids}
    for i,s,j,t in clauses:
        extra.add(frozenset([index[i]*(-1 if s else 1),index[j]*(-1 if t else 1)]))
    simple,visible,fixed,expand=reduce_formula(rows|extra,set(flags),w)
    cost=Counter(expand[i] for i in pay if i in expand)
    offset=len(pay&fixed)
    fresh=1+max(map(abs,expand.values()),default=0)
    more={}
    shifted=[]
    for c in sorted(map(sorted,simple)):
        public=all(abs(i) in visible for i in c)
        if len(c)<=6 or not public and not mixed:
            shifted.append(c)
            continue
        extra,end=chain(c,fresh)
        w.charge('chains',end-fresh,200000)
        if public:
            for j in range(fresh,end):
                visible.add(j)
                more[-j]=j
        shifted.extend(extra)
        fresh=end
    simple=shifted
    seq=graded_order(simple,visible,{**expand,**{-j:j for j in range(1,fresh)}},w)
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
    signs.update(more)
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

from split810 import solve,read
def test(key,args,r,mixed):
    a=Budget();b=Budget()
    out=dict(key=key,price=r['price'],d=r['d'],mixed=mixed,hidden=a,count=b)
    try:
        base,on,signs,terms=local(args,set(r['active']),set(r['labels']),r['clauses'],a,mixed)
        eqs=[({int(i):v for i,v in row.items()},t) for row,t in r['eqs']]
        hist=solve(signs,on,eqs,base,terms,b)
        assert hist[r['d']]==r['n']
        j=next(o['joint'] for o in read('induced808/run.log') if r['key']==o['key'] and r['price']==o['price'])
        assert j>=sum(hist.values())
        if key!=((16,0),7):
            prev=next(o for o in read('split810/main.log') if r['key']==o['key'] and r['price']==o['price'])
            assert hist=={int(i):n for i,n in prev['hist'].items()}
        out.update(impossible=j-sum(hist.values()),hist=hist,other=sum(hist.values())-r['n'])
    except OverflowError as e:out['unknown']=str(e)
    print(json.dumps(out,sort_keys=True))
if __name__=='__main__':
    rows=read('transfer806/panel.log')
    for key,args in cases():
        for r in rows:
            if r['key']!=json.loads(json.dumps(key)):continue
            if (key in ['double','greedy'] and r['price'] in ['sign','path']) or (key==((16,0),7) and r['price']=='path'):
                for mixed in [False,True]:
                    gc.collect()
                    test(key,args,r,mixed)
