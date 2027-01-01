from pathlib import Path
import json
from collections import Counter
rows=[json.loads(l) for l in (Path(__file__).parent/'main.log').read_text().splitlines()]
tot=Counter()
for r in rows:
    if 'unknown' in r:print('unknown',r['key'],r['unknown']);continue
    w,b=Counter(r['work']),Counter(r['base'])
    a=w['pairs']+w['expansion']
    print(r['key'],r['power'],r['terms'],r['size'],w['pairs'],w['expansion'],b['pairs'],round(a/b['pairs'],4))
    tot.update(dict(done=1,covered=r['size'],pairs=w['pairs'],expansion=w['expansion'],base=b['pairs'],div=w['div'],test=w['divtest'],win=a<b['pairs'],states=w['residual'],orig=b['states']))
print(dict(tot))
