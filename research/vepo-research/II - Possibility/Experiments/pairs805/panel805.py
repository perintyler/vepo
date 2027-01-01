from pairs805 import project,count,components
from pathlib import Path
import json,gc
from factored_spectrum import FactoredSpectrum
from factored_query import Slice
from scope719 import cases
from laws804 import trace,moves,laws,volume,Budget
E=Path(__file__).parent
def trial(key,args,r):
    assert r['key']==json.loads(json.dumps(key))
    w=Budget()
    out=dict(key=key,d=r['d'],n=r['ties'],work=w)
    try:
        z=FactoredSpectrum(*args,delay=8 if key in ['double','greedy',((16,0),5)] else 2)
        q=Slice(z,r['d'])
        weights=[j%13-6 for j in range(z.size)]
        dag=trace(q,weights,w)
        assert dag[0]==(r['v'],r['ties'])
        active,rows=moves(z,dag,w)
        opt=q.minimize(weights,Budget())
        assert opt.changes==active or sum(weights[j] for j in active)==opt.cost
        ids,eqs=laws(rows,active,w)
        assert ids==r['optional']
        out.update(active=sorted(active),labels=ids,eqs=eqs,rank=len(ids)-len(eqs),distinct=len(rows))
        n=volume(ids,eqs,w)
        assert n>=r['ties']
        clauses=project(z,dag,ids,w)
        groups=list(components(ids,clauses))
        out.update(hull=n,clauses=clauses,groups=[g for g in groups if len(g)>1])
        binary,combined=count(ids,eqs,clauses,w)
        assert min(n,binary)>=combined>=r['ties']
        out.update(binary=binary,combined=combined)
    except OverflowError as e:out['unknown']=str(e)
    print(json.dumps(out,sort_keys=True))
if __name__=='__main__':
    logs=(E/'../marginals803/panel.log').read_text().splitlines()
    for (key,args),line in zip(cases(),logs,strict=True):
        gc.collect()
        trial(key,args,json.loads(line))
