from pathlib import Path
import json
from stability import Region
d=Path(__file__).parent.parent
s=json.loads((d/'264-portfolio/workflow.json').read_text())
points=[r['cost'] for r in json.loads((d/'277-atlas/report.json').read_text())]
r=Region(s,points)
from acceleration import accelerate
from progress import _bits
from itertools import product
import json
for name,cap in [('unit',{e:min(w,1) for e,w in r.prices.items()}),('full',None)]:
    grants,stats=accelerate(r,cap)
    print(name,len(grants),stats,flush=True)
    print(sorted(grants.items()),flush=True)
    assert stats['occurrences']<=100000
    ps,m,w,names=r.graph
    files={e:tuple(_bits(mask)) for e,mask in m.items()}
    work={e:x-grants.get(r.origin.get(e),0) for e,x in w.items()}
    visits=0
    for f,(a,b,c) in zip(r.parts,r.points):
        for picks in product(*map(range,f.sizes)):
            visits+=1
            assert visits<=25000
            path=f.select(picks)
            times={}
            total=span=0
            for e in zip((-1,)+path,path):
                total+=work[e]
                end=work[e]+max((times.get(z,0) for z in files[e]),default=0)
                span=max(span,end)
                for z in files[e]:times[z]=end
            assert a-total==b-span==stats['total']
    print('checked',visits,flush=True)
