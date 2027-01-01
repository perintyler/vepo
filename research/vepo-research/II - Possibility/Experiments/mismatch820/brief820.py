import json
from collections import Counter
from pathlib import Path
rows=[json.loads(l) for l in (Path(__file__).parent/'main.log').read_text().splitlines()]
tot=Counter()
original=[json.loads(l) for l in (Path(__file__).parent/'../mates819/main.log').read_text().splitlines()]
for r,o in zip(rows,original,strict=True):
    assert r['key']==o['key']
    if 'unknown' not in o and 'unknown' not in r:
        for k in ('free','partial','mass'):assert o[k]==r[k]
        tot.update(dict(old=o['work']['memo'],matched=r['work']['memo'],better=r['work']['memo']<o['work']['memo']))
    w=Counter(r['work'])
    if 'unknown' in r:print('unknown',r['key'],r['unknown'],w['memo']);continue
    f=len(r['free']);p=len(r['partial'])
    print(r['key'],r['low'],f,r['high'],r['power'],p,w['dag'],w['memo'])
    tot.update(dict(done=1,actual=f,partial=p,states=w['memo'],arcs=w['links'],push=w['push'],dag=w['dag'],hit=r['high']==f))
print(dict(tot))
