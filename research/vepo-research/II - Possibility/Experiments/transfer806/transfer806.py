from pairs805 import project,count,components
from pathlib import Path
import json,gc
from factored_spectrum import FactoredSpectrum
from factored_query import Slice
from scope719 import cases
from laws804 import trace,moves,laws,volume,Budget
E=Path(__file__).parent
from random import Random
from effect_prices import witness

def variants(chunks):
    yield 'bytes',[b for _,_,b in chunks]
    yield 'unit',[1]*len(chunks)
    rng=Random(806)
    sign={p:rng.choice([-1,1]) for p in sorted({p for p,t,b in chunks})}
    yield 'path',[sign[p] for p,t,b in chunks]
    rng=Random(806)
    yield 'sign',[rng.choice([-1,1]) for _ in chunks]
    rng=Random(807)
    yield 'six',[rng.choice(list(range(-6,0))+list(range(1,7))) for _ in chunks]

def ask(key,args,q,tag,weights):
    z=q.index
    w=Budget()
    out=dict(key=key,d=q.distance,price=tag,work=w)
    assert all(weights)
    try:
        dag=trace(q,weights,w)
        v,n=dag[0]
        out.update(n=n,v=v)
        active,rows=moves(z,dag,w)
        assert sum(weights[i] for i in active)==v
        if tag in ('bytes','six'):
            opt=q.minimize(weights,Budget())
            assert (opt.cost,opt.count)==(v,n)
        if tag=='bytes' and key in ('double','greedy'):
            bill,old,new,ctrl=witness(*args,active,q.distance)
            assert bill[1]==v and sum(old[i]!=new[i] for i in old)==q.distance
            out.update(bill=bill,direct=ctrl)
        out.update(optional=len(set().union(*rows)))
        ids,eqs=laws(rows,active,w)
        out.update(active=sorted(active),labels=ids,eqs=eqs,rank=len(ids)-len(eqs),distinct=len(rows))
        clauses=project(z,dag,ids,w)
        groups=list(components(ids,clauses))
        out.update(clauses=clauses,groups=[g for g in groups if len(g)>1])
        h=volume(ids,eqs,w)
        assert h>=n
        out.update(hull=h)
        binary,combined=count(ids,eqs,clauses,w)
        assert min(h,binary)>=combined>=n
        out.update(binary=binary,combined=combined)
    except OverflowError as e:out['unknown']=str(e)
    print(json.dumps(out,sort_keys=True))
def trial(key,args,r):
    assert r['key']==json.loads(json.dumps(key))
    z=FactoredSpectrum(*args,delay=8 if key in ['double','greedy'] else 2)
    q=Slice(z,r['d'])
    for tag,ws in variants(args[-1]):
        gc.collect()
        ask(key,args,q,tag,ws)
if __name__=='__main__':
    logs=(E/'../marginals803/panel.log').read_text().splitlines()
    for (key,args),line in zip(cases(),logs,strict=True):
        gc.collect()
        if key in ['double','greedy',((16,0),7),((8,0),0),((96,80),5)]:
            trial(key,args,json.loads(line))
