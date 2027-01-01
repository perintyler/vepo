from progress import _bits
from pathlib import Path
import json
from portfolio import parse,check
from residual import compile_routes,TooWide
from collections import Counter,defaultdict
from random import Random
d=Path(__file__).parent.parent/'264-portfolio'
s,p=[json.loads((d/(x+'.json')).read_text()) for x in ('workflow','program')]
ps,m,w,t=parse(s)
assert check(s,p)['routes']==21384
rng=Random(272)
used=0
for h,g in enumerate(p['modes']):
    try:
        machine=compile_routes(g,m,6)
    except TooWide as e:
        print('abstain',h,e.args)
        continue
    links=sorted(machine.matrices)
    tolls={e:rng.randint(-4,4) for e in links}
    out=defaultdict(list)
    for u,v in links:out[u].append(v)
    print(h,Counter(map(len,machine.states.values())),machine.probes,sum(len(z)*len(z[0]) for z in machine.matrices.values()),flush=True)
    freq=defaultdict(int)
    def traverse(path,cost,extra,states):
        global used
        u=path[-1]
        if u==machine.stop:
            used+=1
            assert used<=25000 and min(states)==cost
            yield cost,extra,path
            return
        for v in out[u]:
            e=u,v
            z=cost
            for f in _bits(m[e]):
                z+=freq[f]
                freq[f]+=1
            future=[min(a+b for a,b in zip(states,col)) for col in zip(*machine.matrices[e])]
            yield from traverse(path+(v,),z,extra+tolls[e],future)
            for f in _bits(m[e]):freq[f]-=1
    rows=list(traverse((-1,),0,0,[0]))
    best=machine.best()
    assert best==min((z,x) for z,k,x in rows)
    assert machine.best(tolls)==min((z+k,x) for z,k,x in rows)
    print(h,len(rows),best[0],sum(z==best[0] for z,k,x in rows),machine.best(tolls)[0],flush=True)
print('used',used)
