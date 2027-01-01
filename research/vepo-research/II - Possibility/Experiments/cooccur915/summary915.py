from collections import Counter
import json
from pathlib import Path
rows=list(map(json.loads,(Path(__file__).parent/'main.log').read_text().splitlines()))
s=Counter()
for r in rows:
    s.update(r['summary'])
    print(r['key'],r['summary'])
    for tag,p in r['paths'].items():
        visits=p['visits']
        violated=sum(v>0 for v in visits)
        s.update(visits=len(visits),bad=violated,middle=int(p['middle']>0),schedules=int(violated>0))
        print(tag,len(visits),violated,p['middle'],max(visits))
print(s)
assert len(rows)==7
