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

from factored_spectrum import Recipe
from nearest_reduce import elimination_order
from effect_spectrum import Histograms
from split810 import linear,read
from effect_consensus import bounded

def solve(args,active,ids,clauses,eqs,w,cutoff=6):
    rows,pay,flags=formula(*args,w)
    index={j:i for i,j in flags.items()}
    extra={frozenset([i if j in active else -i]) for i,j in flags.items() if j not in ids}
    for i,s,j,t in clauses:
        extra.add(frozenset([index[i]*(-1 if s else 1),index[j]*(-1 if t else 1)]))
    simple,visible,fixed,expand=reduce_formula(rows|extra,set(flags),w)
    cost=Counter(expand[i] for i in pay if i in expand)
    offset=len(pay&fixed)
    signs={j:expand[i] for i,j in flags.items() if i in expand}
    on={j for i,j in flags.items() if i in fixed}
    long=[]
    simple=set(simple)
    for co,b in linear(signs,on,eqs):
        if not co:
            if b:return {}
        elif len(co)<=cutoff:
            w.charge("eqs",len(co)*(1<<len(co)))
            for bits in product((0,1),repeat=len(co)):
                if sum(x*y for x,y in zip(co.values(),bits))!=b:
                    simple.add(frozenset(-i if x else i for i,x in zip(co,bits)))
        else:long.append((co,b))
    seq=elimination_order(simple,visible,expand,w,8)
    recipe=Recipe(w)
    root=Histograms(seq,recipe,w).compile(seq,simple,visible,cost,offset)
    return tally(recipe,root,long,w)

def tally(c,root,long,w):
    live=c.reachable(root)
    wanted=tuple(b for co,b in long)
    k=len(long)
    w["balances"]=k
    uses=Counter()
    for p in live:
        op,x,y,base=c.proofs[p]
        uses[x.proof]+=1
        if op!='lit':uses[y.proof]+=1
    done={0:{(0,)*(k+1):1}}
    for p in live:
        w.charge("live",1)
        op,x,y,base=c.proofs[p]
        tab=done[p]={}
        def add(key,n):
            if key not in tab:
                if len(tab)>=250000:raise OverflowError("frontier")
                w.charge("entries",1,2000000)
            tab[key]=bounded(tab.get(key,0)+n)
        if op=='mul':
            a,b=done[x.proof],done[y.proof]
            assert base==x.shift+y.shift
            w.charge("dot",(k+1)*len(a)*len(b))
            for left,l in a.items():
                for right,r in b.items():
                    add(tuple(i+j for i,j in zip(left,right)),l*r)
        else:
            for e in ([x] if op=='lit' else (x,y)):
                vec=(e.shift-base,)+tuple(co.get(y,0) if op=='lit' else 0 for co,b in long)
                w.charge("extensions",(k+1)*len(done[e.proof]))
                for key,n in done[e.proof].items():
                    add(tuple(i+j for i,j in zip(vec,key)),n)
        for e in ([x] if op=='lit' else (x,y)):
            uses[e.proof]-=1
            if not uses[e.proof]:del done[e.proof]
    return {v[0]+root.shift:n for v,n in done[root.proof].items() if v[1:]==wanted}

def ask(key,args,r):
    w=Budget()
    out=dict(key=key,price=r['price'],d=r['d'],work=w)
    try:
        eqs=[({int(i):v for i,v in row.items()},t) for row,t in r['eqs']]
        hist=solve(args,set(r['active']),set(r['labels']),r['clauses'],eqs,w)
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
                gc.collect()
                ask(key,args,r)

