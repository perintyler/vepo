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

def solve(args,active,ids,w):
    rows,pay,flags=formula(*args,w)
    index={j:i for i,j in flags.items()}
    extra={frozenset([i if j in active else -i]) for i,j in flags.items() if j not in ids}
    simple,visible,fixed,expand=reduce_formula(rows|extra,set(flags),w)
    cost=Counter(expand[i] for i in pay if i in expand)
    offset=len(pay&fixed)
    signs={j:expand[i] for i,j in flags.items() if i in expand}
    on={j for i,j in flags.items() if i in fixed}
    seq=elimination_order(simple,visible,expand,w,8)
    recipe=Recipe(w)
    root=Histograms(seq,recipe,w).compile(seq,simple,visible,cost,offset)
    return tally(recipe,root,Counter(signs.values()),len(on),w)

def tally(c,root,amount,fixed,w):
    live=c.reachable(root)
    uses=Counter()
    for p in live:
        op,x,y,base=c.proofs[p]
        uses[x.proof]+=1
        if op!='lit':uses[y.proof]+=1
    done={0:{0:(1,0,1,0,1)}}
    for p in live:
        w.charge("live",1)
        op,x,y,base=c.proofs[p]
        tab=done[p]={}
        def add(key,n,a,b,r,s):
            if key not in tab:
                w.charge('entries',1,2000000)
                tab[key]=bounded(n),a,b,r,s
            else:
                m,lo,l,hi,h=tab[key]
                tab[key]=(bounded(n+m),min(a,lo),l if a>lo else b if a<lo else b+l,
                          max(r,hi),h if r<hi else s if r>hi else s+h)
        if op=='mul':
            left,right=done[x.proof],done[y.proof]
            assert base==x.shift+y.shift
            w.charge('pairs',len(left)*len(right))
            for i,(n,a,b,r,s) in left.items():
                for j,(m,f,g,h,t) in right.items():
                    add(i+j,n*m,a+f,b*g,r+h,s*t)
        else:
            for e in ([x] if op=='lit' else (x,y)):
                off=e.shift-base
                inc=amount[y] if op=='lit' else 0
                w.charge("extensions",len(done[e.proof]))
                for i,(n,a,b,r,s) in done[e.proof].items():
                    add(i+inc,n,a+off,b,r+off,s)
        for e in ([x] if op=='lit' else (x,y)):
            uses[e.proof]-=1
            if not uses[e.proof]:del done[e.proof]
    return {i+fixed:(n,a+root.shift,b,r+root.shift,s) for i,(n,a,b,r,s) in done[root.proof].items()}

