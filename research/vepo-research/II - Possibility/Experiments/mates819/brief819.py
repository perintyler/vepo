import json
from collections import Counter
from pathlib import Path
rows=[json.loads(l) for l in (Path(__file__).parent/'main.log').read_text().splitlines()]
tot=Counter()
for r in rows:
    w=Counter(r['work'])
    if 'unknown' in r:print('unknown',r['key'],r['unknown'],w['memo']);continue
    f=len(r['free']);p=len(r['partial'])
    print(r['key'],r['low'],f,r['high'],r['power'],p,w['dag'],w['memo'])
    tot.update(dict(done=1,actual=f,partial=p,states=w['memo'],arcs=w['links'],push=w['push'],dag=w['dag'],hit=r['high']==f))
print(dict(tot))
