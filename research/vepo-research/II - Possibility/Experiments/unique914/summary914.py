import json
from collections import Counter
from pathlib import Path
rows=list(map(json.loads,(Path(__file__).parent/'main.log').read_text().splitlines()))
assert len(rows)==8
s=Counter()
for r in rows[1:]:
    print(r['key'],r['summary'],r['work'].get('depth'),r['work'].get('attempts'))
    s.update(r['summary'])
    s.update({'work_'+k:v for k,v in r['work'].items()})
assert s['multi']==1221
print(s)
