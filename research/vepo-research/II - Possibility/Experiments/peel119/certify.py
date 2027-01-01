from diagnose import *
from migration_check import verify
for tag in history:
    f=Data(loadgraph(tag))
    t=Layout(f)
    (bound,C),best=f.peel(False)
    path=t.bridge(f.U)
    for iteration in range(10):
        if t.evaluate(path)<=best:break
        p=improve(t,path)
        if not p:break
        path=p
    cost=list(map(f.cost,path))
    z=Scheduler(list(range(f.n)),f.a,f.b,Budget())
    pairs={str(b.bit_length()):z.pack(C,b) for b in bits(C) if z.forced(C,b)<best}
    order=[(x^y).bit_length()-1 for x,y in zip(path,path[1:])]
    plan=dict(core=C,lower=best,upper=max(cost),misses=cost,order=order,pairs=pairs)
    x=verify(z.paths,f.a,f.b,plan,z.charge)
    assert f.concrete(x)==best==max(cost)
    print(tag,labels(C),bound,best,iteration,pairs,t.w,f.d.visits)
    Path(sys.argv[1],tag+'plan.json').write_text(json.dumps(plan))
