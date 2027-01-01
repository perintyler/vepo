from collections import Counter
from pathlib import Path
import json
rows=list(map(json.loads,(Path(__file__).parent/'main.log').read_text().splitlines()))
assert len(rows)==8
tot=Counter()
for r in rows[1:]:
    print(r['key'],r['summary'],r['hops'],r['work']['depth'])
    for k,v in r['summary'].items():
        if k.endswith('max'):tot[k]=max(tot[k],v)
        else:tot[k]+=v
    for k,v in r['hops'].items():tot['hops'+k]+=v
    for k,v in r['work'].items():
        if k=='depth':tot[k]=max(tot[k],v)
        else:tot['work_'+k]+=v
print(tot)
