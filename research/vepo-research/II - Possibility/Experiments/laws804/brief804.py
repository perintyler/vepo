import json,math
from pathlib import Path
from collections import Counter
rows=[json.loads(l) for l in (Path(__file__).parent/'panel.log').read_text().splitlines()]
tot=Counter()
for r in rows:
    if r.get("unknown"):
        print(r["key"],r["unknown"])
        continue
    m=len(r["labels"])
    k=r["rank"]
    n,h=r["n"],r["hull"]
    w=r['work']
    tot.update(dict(done=1,eq=h==n,cube=2**k==n,free=m==k,m=m,r=k,ties=n,hull=h,arcs=w.get('arcs',0),live=w.get('reached',0),states=w.get('states',0),dp=w.get('dp',0)))
    print(r["key"],n,h,round(h/n,5),m,k,r['distinct'],w.get('reached',0),w.get('arcs',0),w.get('dp',0))
    if r['key'] in ['double','greedy']:
        print('laws',[(dict(Counter(q.values())),b) for q,b in r['eqs']])
print(dict(tot))
