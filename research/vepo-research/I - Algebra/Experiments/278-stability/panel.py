from pathlib import Path
import json
from stability import Region
d=Path(__file__).parent.parent
s=json.loads((d/'264-portfolio/workflow.json').read_text())
points=[r['cost'] for r in json.loads((d/'277-atlas/report.json').read_text())]
r=Region(s,points)
unused=r.prices.keys()-r.used
print(len(r.prices),len(r.used),len(r.essential),len(unused))
for e,x in r.prices.items():
    assert r.stable({e:(x,x+1)})==(e not in r.essential,e not in r.used)
print('all raises',r.stable({e:(r.prices[e],r.prices[e]+9) for e in unused}),flush=True)
print('unit',sum(r.prices[e]>0 for e in unused),r.stable({e:(max(0,r.prices[e]-1),r.prices[e]+1) for e in unused}))
