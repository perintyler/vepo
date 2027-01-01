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
    print('widths',len(visible),Counter((len(c),len({abs(i) for i in c}-visible)) for c in simple if len(c)>5))
    return
r=next(json.loads(l) for l in (E/'../transfer806/panel.log').read_text().splitlines() if json.loads(l)['key']==[[16,0],7] and json.loads(l)['price']=='path')
args=next(a for k,a in cases() if k==((16,0),7))
local(args,set(r['active']),set(r['labels']),r['clauses'],Budget())
