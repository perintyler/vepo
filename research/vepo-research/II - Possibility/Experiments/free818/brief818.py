from pathlib import Path
from collections import Counter
import json
rows=[json.loads(l) for l in (Path(__file__).parent/'main.log').read_text().splitlines()]
tot=Counter()
for r in rows:
    if 'unknown' in r:print('unknown',r['key'],r['unknown']);continue
    a,b,c,k=len(r['low']),len(r['upper']),len(r['unit']),r['power']
    print(r['key'],a,b,c,k,b-a)
    tot.update(dict(done=1,low=a,high=b,unit=c,power=k,exact=a==b,near=5*a>=4*k,same=b==k))
print(dict(tot))
