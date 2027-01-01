from pathlib import Path
import json
from stability import Region
d=Path(__file__).parent.parent
s=json.loads((d/'264-portfolio/workflow.json').read_text())
points=[r['cost'] for r in json.loads((d/'277-atlas/report.json').read_text())]
r=Region(s,points)
from concessions import obstructions,block
from collections import Counter
r=Region(s,points)
jobs,weak,strong,stats=obstructions(r)
print(len(jobs),stats,flush=True)
for k,rows in enumerate((weak,strong)):
    fixed=block(rows)
    print(k,len(rows),Counter(x.bit_count() for x in rows),fixed.bit_count(),[e for i,e in enumerate(jobs) if fixed>>i&1],flush=True)
    print([tuple(e for i,e in enumerate(jobs) if z>>i&1) for z in rows[:25]])
    trial={e:(r.prices[e]-1,r.prices[e]) for i,e in enumerate(jobs) if not fixed>>i&1}
    result=r.stable(trial)
    assert result[k]
    print('low',result)
