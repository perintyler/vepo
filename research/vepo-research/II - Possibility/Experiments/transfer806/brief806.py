import json
from pathlib import Path
from collections import Counter
rows=[json.loads(l) for l in (Path(__file__).parent/'panel.log').read_text().splitlines()]
tot=Counter()
for r in rows:
    n=r.get('n')
    print(r['key'],r['price'],r.get('v'),n,r.get('optional'),len(r.get('eqs',[])),max(map(len,r.get('groups',[])),default=0),r.get('combined'),r.get('unknown'),r.get('bill'))
    if r.get('unknown'):
        tot.update([r['unknown']])
    else:
        tot.update(dict(full=1,joint=n==r['combined'],binary=n==r['binary'],affine=n==r['hull'],trillion=n>=10**12,strict=n<r['combined']))
print(dict(tot))
