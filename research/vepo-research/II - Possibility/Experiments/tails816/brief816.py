import json
from pathlib import Path
from collections import Counter
rows=[json.loads(l) for l in (Path(__file__).parent/'main.log').read_text().splitlines()]
tot=Counter()
for r in rows:
    if 'unknown' in r:print('unknown',r['key'],r['unknown']);continue
    w,b=Counter(r['work']),Counter(r['base'])
    pairs=w['pairs']+w['block']
    print(r['key'],r['B'],w['covered'],r['n'],pairs,b['pairs'],round(pairs/b['pairs'],4),w['memo'])
    if r['B']==1:
        tot.update(dict(cases=1,layers=r['n'],slots=pairs,base=b['pairs'],face=w['pairs'],fallback=w['block'],newstates=w['states']+w['memo']+w['power_rows'],oldstates=b['states'],hit=w['covered_calls'],demand=w['demand'],win=pairs<b['pairs']))
print(dict(tot))
