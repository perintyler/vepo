from chain import writes
from verify_prices import history
from git_replay import TIP,Index,fold,snapshot
from guards import Plan,compose
from collections import Counter
from random import Random
jobs,edges,p=history()
n=len(jobs)
z=writes(jobs)
final=snapshot(TIP)
assert z.order==tuple(sorted((i,j) for i,j,w in edges))
assert z.final==len(final)
e={(i,j):w for i,j,w in edges}
g={(i,j):w for i,j,w in z.splits}
import json
from pathlib import Path
from optima import recover
from itertools import product
print('deltas',[(i,j,e[i,j],w) for i,j,w in z.splits if w!=e[i,j]])
assert set(e)==set(g) and all(g[t]>=e[t] for t in e)
for h,name in [(3,'all3.json'),(4,'cert4.json')]:
    rows=[[abs(i*h//n-t) for t in range(h)] for i in range(n)]
    x,q,f=json.loads(Path('research/delta-algebra',name).read_text())
    r=recover(rows,edges,x,q,f)
    assert r.exact
    def cost(y):return z.price(y)+sum(c[a] for c,a in zip(rows,y))
    assert cost(x)==r.price+z.final
    print(h,cost(x),Counter(cost(y) for y in product(*r.domains) if r.accepts(y)))
