from pathlib import Path
import json
from stability import Region
d=Path(__file__).parent.parent
s=json.loads((d/'264-portfolio/workflow.json').read_text())
points=[r['cost'] for r in json.loads((d/'277-atlas/report.json').read_text())]
from concessions import obstructions
r=Region(s,points)
dd,weak,strong,stats=obstructions(r)
jobs=dd.jobs
print(len(jobs),stats,len(dd.nodes),flush=True)
for k,rule in enumerate((weak,strong)):
    fixed=dd.withhold(rule)
    print(k,dd.size(dd.minima(rule)),len(dd.nodes),fixed.bit_count(),[e for i,e in enumerate(jobs) if fixed>>i&1],flush=True)
    trial={e:(r.prices[e]-1,r.prices[e]) for i,e in enumerate(jobs) if not fixed>>i&1}
    result=r.stable(trial)
    assert result[k] and not dd.accepts(rule,~fixed)
    print('low',result)
from concessions import minimal_sets
from collections import Counter
assert weak==strong
sets=list(minimal_sets(dd,strong))
print('sizes',Counter(z.bit_count() for z in sets))
for z in sets:
    assert dd.accepts(strong,z)
    assert all(not dd.accepts(strong,z^(1<<i)) for i in range(len(jobs)) if z>>i&1)
    print([e for i,e in enumerate(jobs) if z>>i&1])
visited=0
def transversal(rows):
    global visited
    visited+=1
    assert visited<=100000
    if not rows:return 0
    p=min(rows,key=int.bit_count)
    return 1+min(transversal([x for x in rows if not (x>>i&1)]) for i in range(p.bit_length()) if p>>i&1)
assert transversal(sets)==fixed.bit_count()
print(visited)
