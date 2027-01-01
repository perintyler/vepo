from opt600 import *
from all_rewards import Optimizer
from all_callers import Selector
from fractions import Fraction
from retention_proof import Certificate
p,D,dag,b,Q,ix=read()
_,_,C,J,H,_,_=cached()
doc=json.loads(Path('research/possibility/retention_proof.json').read_text())
idx=Certificate(doc,set(ix.reference),C,p.chunks,p.a.total,Work())
seed=SimpleNamespace(index=idx,clauses=C,newer=set(D),problem=p)
s=Selector(seed)
a=Optimizer(s)
print('graph',s.mapping,a.mapping,dict(a.work))
V=[p.chunks[j][4]*p.a.total for j in D]
rng=Random(603)
cases=[(V,0),([0]*len(D),0),([v*2 for v in V],1<<D.index(924))]
cases.extend(([v*rng.randrange(8) for v in V],rng.getrandbits(503)&rng.getrandbits(503)) for _ in range(54))
w=Work()
for i,(v,m) in enumerate(cases):
    scale=1 if i<3 else 3
    obj,loss,x,actual=a.optimize({j:Fraction(v[k],p.a.total*scale) for k,j in enumerate(D)},[D[k] for k in bits(m)])
    z=Work()
    optimum=baseline(dag,{u:scale*c for u,c in Q.items()},v,m,z)+scale*b
    assert optimum==obj*p.a.total*scale
    assert cost(p,x)==loss
    for k,n in z.items():w.charge(k,n)
    if i<3:print('check',i,float(obj),len(actual))
print('baseline',len(cases),dict(w))
