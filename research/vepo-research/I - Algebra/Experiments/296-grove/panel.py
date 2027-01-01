from grove import forest,profile3,join,price,two,options,_partition,_positive
from canopy import size
from pooled import project
from source import paths,TIP
out=((0,0,0,0),)
pairs=0
for t in forest(paths):
    stats=[]
    x=profile3(t,stats)
    out=join(out,x)
    pairs+=sum(a*b for a,b,c in stats)
    assert pairs<2000000
    caches=[m.cache_info().currsize for m in (price,two,options,_partition,_positive)]
    assert sum(caches)<1000000
    print(size(t),len(x),project(x),len(out),pairs,caches,flush=True)
print(TIP,len(out),project(out))
print(out)
from expose import probe_three
from totalgate import context
front=project(out)
visible=[min((v for v in out if max(v)==w and v[-1]==e)) for w,e in front]
print('visible',visible)
costs=[]
for p in out:
    box=p[:3]
    assert probe_three(out,box) and not probe_three(tuple(q for q in out if q!=p),box)
    t=context(p)
    assert tuple(t.worst-x for x in t.charges())==p[:2]
    costs.append(sum(g.bits for g in t.gates))
print('tests',len(costs),min(costs),max(costs))
