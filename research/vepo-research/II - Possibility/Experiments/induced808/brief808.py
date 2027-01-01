from pathlib import Path
import json
rows=[json.loads(l) for l in (Path(__file__).parent/'run.log').read_text().splitlines()]
old=[json.loads(l) for l in (Path(__file__).parent/'../rescue807/run.log').read_text().splitlines()]
assert len(rows)==21
for r,prev in zip(rows,old,strict=True):
    for k in ('key','price','n','joint','affine','binary'):
        if k in prev:assert r[k]==prev[k]
    if r.get('joint')!=r['n']: print('surplus',r.get('joint',0)-r['n'],r.get('joint',0)/r['n']-1)
    print(r['key'],r['price'],r.get('joint'),r['n'],r.get('jointerror',''),round(r.get('joint',0)/r['n'],6))
for arm in ('affine','binary','joint'):
    print(arm,sum(arm in r for r in rows),sum(r.get(arm)==r['n'] for r in rows))
