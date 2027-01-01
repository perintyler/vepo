import json
from collections import Counter
from pathlib import Path
from grid import matching,union
rows=[5,5,6,6,9,9,10,10]
def audit(p):
    cases=json.loads(p.read_text())
    outputs=[]
    scores=Counter()
    gaps=Counter()
    for e in cases:
        live=[r for i,r in enumerate(rows) if e['active']>>i&1]
        known=0
        for r in live:
            avail=r&~known
            known|=avail&-avail
        need=union(live)
        est={'local':8+len(live),'greedy':8+need.bit_count()-known.bit_count(),'two':8+(need&12).bit_count()}
        true=[o['report'] for o in e['observed']]
        for label,z in e['result'].items():
            assert z['reports']==true
            est[label]=z['probes']
        for key,val in est.items():
            assert val>=e['oracle']==8+need.bit_count()-len(matching(live))
            scores[key]+=val
            gaps[key,val-e['oracle']]+=1
        outputs.append((e['active'],e['missing'],est))
    print(scores,gaps)
    return outputs
base=Path(__file__).parent
assert audit(base/'payload1.json')==audit(base/'payload2.json')
