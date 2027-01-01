import json
from pathlib import Path
from collections import Counter
rows=list(map(json.loads,(Path(__file__).parent/'again.log').read_text().splitlines()))
assert len(rows)==14
s=Counter()
for z in rows:
    a=z['audit']
    for k in ['boundaries','images','versions']:s[k]+=a[k]
    for k in ['single','shared','queries']:s[k]+=z['proof'][k]
    for k in ['visits','logical','source_bytes','materialized']:s[k]+=a['work'][k]
    print(z['key'],z['tag'],a['boundaries'],a['versions'],z['prices'],z['proof']['single'],z['proof']['shared'])
print(s)
