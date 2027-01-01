import json
from pathlib import Path
from collections import Counter
rows=[json.loads(l) for l in (Path(__file__).parent/'panel.log').read_text().splitlines()]
tot=Counter()
for r in rows:
    if r.get('unknown'):
        print(r['key'],r['unknown'])
        continue
    c=r['combined']
    n=r['n']
    b=r['binary']
    h=r['hull']
    print(r['key'],n,c,b,round(c/n,6),len(r['clauses']),list(map(len,r['groups'])))
    w=r['work']
    tot.update(dict(done=1,affine=n==h,pairs=n==b,both=n==c,strict=c<min(b,h),cross=w.get('cross',0),enum=w.get('enum',0),dp=w.get('dp',0),queries=w.get('queries',0)))
print(dict(tot))
