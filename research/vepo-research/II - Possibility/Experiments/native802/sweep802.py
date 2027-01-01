import gc, json, sys, ast
from pathlib import Path
from scope719 import cases
from shape764 import get
from factored_spectrum import FactoredSpectrum
from factored_query import Slice
from effect_spectrum import Budget
from effect_prices import witness
E=Path(sys.argv[1])
def trial(name,args,row):
    assert row['name']==json.loads(json.dumps(name))
    z=FactoredSpectrum(*args,delay=row['delay'])
    lo,c=get(name)
    target={lo+i:n for i,n in enumerate(c) if n}
    assert z.counts==target
    d=max(target,key=target.get)
    assert d==row['d']
    q=Slice(z,d)
    assert q.frequency==tuple(row['counts'])
    w=Budget()
    o=q.minimize([j%13-6 for j in range(len(args[-1]))],w)
    log=dict(name=name,d=d,signed=o.cost,ties=o.count,compiler=z.work,arithmetic=z.arithmetic,votes=q.work,price=w)
    if name in ('double','greedy'):
        assert row['minimum']==o.cost
        bill,old,new,ctrl=witness(*args,o.changes,d)
        assert sum(old[i]!=new[i] for i in old)==d
        log.update(bill=bill,physical=ctrl)
        price=300
        N=q.total
        bs=[u for p,t,u in args[-1]]
        scale=sum(bs)+1
        weights=[(1000000*(N-2*f)+price*N*b)*scale-b for f,b in zip(q.frequency,bs,strict=True)]
        a=q.minimize(weights,Budget())
        loss=sum(N-f if j in a.changes else f for j,f in enumerate(q.frequency))
        B=sum(bs[j] for j in a.changes)
        line=next(l for l in (E/('../rounded785/'+name+'.log')).read_text().splitlines() if l.startswith('curve '))
        ref=ast.literal_eval(line.split(' ',2)[-1])[0]
        assert ref==(B,loss),(ref,B,loss)
        log.update(price300=B,ties300=a.count)
    print(json.dumps(log,sort_keys=True))
rows=[json.loads(l) for l in (E/'../binomial801/new.log').read_text().splitlines()]
assert len(rows)==26
for (name,args),row in zip(cases(),rows,strict=True):
    gc.collect()
    trial(name,args,row)
