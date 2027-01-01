from pathlib import Path
import json
from collections import Counter
rows=[json.loads(l) for l in (Path(__file__).parent/'main.log').read_text().splitlines()]
modes=['base','syntax','merge','scale']
tot={m:Counter() for m in modes}
for r in rows:
    if 'unknown' in r:print('unknown',r['key'],r['unknown']);continue
    print(r['key'],*(r[m].get('pairs',0) for m in modes),r['scale'].get('stored'),r['scale'].get('compare'))
    for m in modes:tot[m].update(r[m])
for m in modes:print(m,dict(tot[m]))
