from pathlib import Path
from collections import Counter
import json,sys
traces=[json.loads(Path(p).read_bytes()) for p in sys.argv[1:]]
assert len(traces)==2 and traces[0]==traces[1]
agg=Counter()
for j,tr in enumerate(traces[0]):
    x=tr['result']
    goal=[e['report'] for e in tr['observed']]
    assert tr['fresh']['report']==goal[j%4]
    for m,r in x.items():
        assert r['reports']==goal
        assert len(r['tape'])==r['calls'] and sum(len(t['idx']) for t in r['tape'])==r['probes']
        for t in r['tape']:
            groups={i//6 for i in t['idx']}
            if len(groups)>1:agg['pooled',m]+=1
    a=tr['active']
    s=not a&32 and (a>>6)&34==34
    assert bool(x['switch']['log']['switches'])==s
    assert x['fixed']['probes']-x['switch']['probes']==int(s and a%64==27)
    agg['saved',j>=112,tr['missing']!=0]+=int(s and a%64==27)
    agg['count',j>=112,tr['missing']!=0]+=1
print(agg)
