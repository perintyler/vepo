from resfix585 import cached
from caller_branch import *
from retention_proof import Certificate
from pathlib import Path
from types import SimpleNamespace
import json
p,r,C,J,H,x,_=cached()
idx=Certificate(json.loads(Path('research/possibility/retention_proof.json').read_text()),set(x.reference),C,p.chunks,p.a.total,Work())
seed=SimpleNamespace(index=idx,clauses=C,newer={j for j in H if r[1].target[j]},problem=p)
for b in [False,True]:
    z=Branch(seed,b)
    print(len(z.domain),z.mapping,dict(z.work))
    print(z.model(z.domain)[0]/p.a.total)
