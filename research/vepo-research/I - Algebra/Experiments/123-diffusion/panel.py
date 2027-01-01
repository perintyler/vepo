from waves import Batch
from collections import Counter
from pathlib import Path
import json
from minibucket import optimize
v,e,b=json.loads(Path(__file__).with_name('case.json').read_text())
batch=Batch(tuple(v),tuple(map(tuple,e)),(),b)
from switch import Switch
from undo import History
atoms=[(i,j) for i,j,w in e for _ in range(w)]+[(0,None)]*b
for h in (2,3,4):
    r=optimize(batch,h)
    print(h,r)
    assert r.lower_bound<=r.worst
    for last in (0,-1):
        assignment=[row[last] for row in r.allowed]
        layers=[[j for j,x in enumerate(assignment) if x==t] for t in range(h)]
        s=Switch(History(len(v),atoms))
        assert r.worst==batch.worst(layers)==sum(len(s.flip(i)) for row in layers for i in reversed(row))
alt=Batch(tuple(reversed(v)),tuple((57-i,57-j,w) for i,j,w in reversed(e)),(),b)
try:r2=optimize(alt,4)
except OverflowError:print('overflow')
else:
    assert (r2.worst,r2.count,r2.volume,r2.menus)==(r.worst,r.count,r.volume,r.menus)
    print('relabel',r2.candidates,r2.visits,r2.products)
