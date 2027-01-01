from pathlib import Path
import json
from collections import Counter,defaultdict
src=Path(__file__).with_name('main.log').read_text().splitlines()
cases=[json.loads(l[5:]) for l in src if l.startswith('case ')]
assert len(cases)==24
A,W,Q=Counter(),Counter(),Counter()
by=defaultdict(list)
hist=Counter()
for p,j,m,n,prices,t,a,w,q in cases:
    A.update(a);W.update(w);Q.update(q)
    assert min(c[1] for c in prices)>0
    by[tuple(p)].append(n)
    hist[len(t)-1]+=1
print(dict(by))
print('hist',dict(hist),'solves',sum((k+1)*n for k,n in hist.items()),'first',sum(c[5][0][0] for c in cases),'final',sum(c[3] for c in cases))
for c in [A,W,Q]:print(dict(c))
