import json
from pathlib import Path
from collections import Counter
rows=[json.loads(l) for l in (Path(__file__).parent/'main.log').read_text().splitlines()]
tot=Counter()
for r in rows:
    if 'unknown' in r:
        print(r['key'],r['unknown'])
        continue
    a,b=r['face'],r['full']
    print(r['key'],r['d'],r['mode'][0],r['M'],r['hit'],r['coverage'],r['size'],r['first'],r['last'],r['holes'],a.get('pairs',0),b.get('pairs',0))
    tot.update(dict(done=1,modes=r['hit'],covered=r['coverage'],size=r['size'],holes=r['holes'],pairs=a.get('pairs',0),baseline=b.get('pairs',0),states=a.get('states',0),dp=b.get('states',0),retained=a['retained'],total=b.get('live',0)))
print(dict(tot))
