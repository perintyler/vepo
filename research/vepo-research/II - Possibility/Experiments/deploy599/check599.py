from resfix585 import *
from all_callers import Selector
from caller_rewards import Synthesis
from retention_proof import Certificate
from random import Random
p,R,C,J,H,ix,_=cached()
doc=json.loads(Path('research/possibility/retention_proof.json').read_text())
idx=Certificate(doc,set(ix.reference),C,p.chunks,p.a.total,Work())
seed=SimpleNamespace(index=idx,clauses=C,newer={j for j in H if R[1].target[j]},problem=p)
s=Selector(seed)
print('rebuilt',s.mapping,len(s.dag.nodes),dict(s.work))
data=Path(__file__).parent.parent/'branch598/proof.log'
assert sha256(data.read_bytes()).hexdigest()=='03de5a3ad1969779665716c0749df249b4a5b3ace4aa971417834ea24d789b07'
D,nodes,items=json.loads(data.read_text().splitlines()[-1][6:])
assert D==s.inputs
w=Work()
V=[0,1]
for i,l,h in nodes[2:]:V.append(s.dag.make(i,V[l],V[h]))
original={j:V[u] for j,u in items if j!=TRUE and (j<pay or u)}
assert s.roots==original
print('identical',len(original),len(s.dag.nodes))
rng=Random(599)
for S in [[],D]+[[j] for j in D]+[[j for j in D if rng.randrange(3)] for _ in range(48)]:
    score,x=s.model(S)
    w.charge('verified',len(p.chunks)*2+len(C))
    assert score==cost(p,x)
print('direct',dict(w))
engine=Synthesis(seed)
for k in range(48):
    S={j for j in sorted(engine.domain) if rng.randrange(9)<k%7}
    _,loss,*_=engine.optimize({},S)
    assert loss==s.model(S)[0]
print('legacy',48)
