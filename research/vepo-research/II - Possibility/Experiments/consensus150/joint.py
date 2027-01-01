from candidates import corpus
from policy import load,reach
from atomic_orders import schedule,replay,Groups,Work,insertion
from pathlib import Path
from itertools import accumulate
from operator import or_
import json
D=Path(__file__).parent
def studies():
    data=load('sensitivity149','output')
    sources=load('integrity144','integrity')
    for tag,f,_ in corpus():
        rows=data[tag]
        ss=[[(i,j) for i,j,n in row['edges']] for row in rows.values()]
        allpairs=set().union(*ss)
        rules=sorted((-i.bit_length(),j.bit_length()) for i,j in allpairs)
        g=Groups(sources[tag]['paths'],rules)
        old=set().union(*(reach(f.n,edges) for edges in ss))
        implied=reach(f.n,allpairs)
        extra=len(implied-old)
        lock=sum(1 for b in g.units if not any(any(b&~u==0 for u in row['units']) for row in rows.values()))
        yield tag,g,f,extra,lock
def run():
    out={}
    for tag,g,f,extra,lock in studies():
        a,b,up,down=g.lift(f.a,f.b)
        p,z=insertion(g,a,b,Work())
        g.realize(p,f.a,f.b,z)
        val=max(z),sum(z)
        r=schedule(g,a,b,up,down)
        if r['status']=='certified':
            check=replay(g,up,down,r)
            plan=r['plan']
            sol=check['peak'],check['total']
            assert sol<=val
        else:
            plan=r['incumbent']
            sol=r['lower'],r['upper'],'open'
        order=g.repair(plan['order'])
        g.realize(order,f.a,f.b,plan['misses'])
        k=plan['misses'].index(plan['upper'])
        assert f.concrete(sum(g.units[j] for j in order[:k]))==plan['upper']
        print(tag,len(g.units),max(x.bit_count() for x in g.units),extra,lock,val,sol,r.get('method'),flush=True)
        out[tag]=dict(result=r,order=order,units=g.units,rules=g.rules)
    (D/'joint.json').write_text(json.dumps(out,sort_keys=True))
if __name__=='__main__':run()
