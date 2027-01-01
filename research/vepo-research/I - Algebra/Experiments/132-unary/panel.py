from verify_prices import history
from optima import recover
from unary import closure,binary
from itertools import product
from pathlib import Path
import json
jobs,edges,_=history()
n=len(jobs)
for h,name in [(3,'all3.json'),(4,'cert4.json')]:
    x,q,f=json.loads(Path('research/delta-algebra',name).read_text())
    costs=[[abs(i*h//n-p) for p in range(h)] for i in range(n)]
    z=recover(costs,edges,x,q,f)
    assert z.exact
    active=[i for i,d in enumerate(z.domains) if len(d)>1]
    domains=[z.domains[i] for i in active]
    sizes=list(map(len,domains))
    profiles=list(product(*(range(k) for k in sizes)))
    def accepts(t):
        y=list(x)
        for i,d,a in zip(active,domains,t):
            y[i]=d[a]
        return z.accepts(y)
    W={v for v in profiles if accepts(v)}
    assert all(tuple(map(op,a,b)) in W for a,b in product(W,repeat=2) for op in (min,max))
    for method in [closure,binary]:
        for rev in [False,True]:
            order=sorted(W,reverse=rev)
            calls,check=method(sizes,lambda scores:max(order,key=lambda y:sum(r[t] for r,t in zip(scores,y))))
            assert {v for v in profiles if check(v)}==W
            print(h,method.__name__,rev,calls,len(W),len(profiles))
