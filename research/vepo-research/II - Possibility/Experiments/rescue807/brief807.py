from pathlib import Path
import json
rows=[json.loads(l) for l in (Path(__file__).parent/'run.log').read_text().splitlines()]
for r in rows:
    print(r['key'],r['price'],r.get('joint'),r['n'],r.get('jointerror',''),round(r.get('joint',0)/r['n'],6))
for arm in ('affine','binary','joint'):
    print(arm,sum(arm in r for r in rows),sum(r.get(arm)==r['n'] for r in rows))
