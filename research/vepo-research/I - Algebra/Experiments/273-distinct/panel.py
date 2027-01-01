import json
from pathlib import Path
from collections import Counter,defaultdict
from distinct import distinct
from residual import compile_routes
from portfolio import parse,check
from progress import _bits
from guards import Plan,compose
from git_replay import Index
from ancestral import first_path
from source import TIP,job,base,scripts,target
d=Path(__file__).parent.parent/'264-portfolio'
s,p=[json.loads((d/(x+'.json')).read_text()) for x in ('workflow','program')]
ps,m,w,t=parse(s)
assert check(s,p)['routes']==21384
def composed(route):
    plan=Plan()
    for e in zip(route,route[1:]):
        plan=compose(plan,job(*e))
        assert plan is not None
    return plan
ref=composed((-1,)+tuple(first_path(base)))
print(TIP,len(scripts))
used=0
for h,g in enumerate(p['modes']):
    machine=compile_routes(g,m)
    opt=distinct(machine)
    out=defaultdict(list)
    for a,b in sorted(machine.matrices):out[a].append(b)
    freq=defaultdict(int)
    def traverse(path,cost):
        global used
        u=path[-1]
        if u==machine.stop:
            used+=1
            assert used<=25000 and cost>=opt.cost
            if cost==opt.cost:
                yield path
            return
        for v in out[u]:
            z=cost
            for f in _bits(m[u,v]):
                z+=freq[f]
                freq[f]+=1
            yield from traverse(path+(v,),z)
            for f in _bits(m[u,v]):freq[f]-=1
    rows=list(traverse((-1,),0))
    assert rows==[opt.select(i) for i in range(opt.size)]
    print('mode',h,opt.cost,opt.runs,opt.size,len(opt.arcs),max(Counter(a for a,i in opt.arcs).values()),flush=True)
    for index in (0,opt.size-1):
        route=opt.select(index)
        assert composed(route)==ref
        state=Index()
        times={}
        for e in zip(route,route[1:]):
            before=sum(state.work.values())
            state.serial(scripts[e])
            work=sum(state.work.values())-before
            end=work+max((times.get(f,0) for f in _bits(m[e])),default=0)
            for f in _bits(m[e]):times[f]=end
        pair=sum(state.work.values()),max(times.values())
        assert state.files==target and pair in {(x,y) for x,y,n in p['frontier']}
        print(index,len(route)-1,pair)
print(used)
