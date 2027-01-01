from pathlib import Path
import json
from crosscost import *
from portfolio import parse,check
from localchoice import split
d=Path(__file__).parent.parent/'264-portfolio'
s,p=[json.loads((d/(x+'.json')).read_text()) for x in ('workflow','program')]
ps,m,w,t=parse(s)
assert check(s,p)['routes']==21384
used=0
for i,g in enumerate(p["modes"]):
    windows=split(g,len(ps)-1)
    graph=interactions(windows,m)
    forced=score(touches((-1,)+assemble(windows,{}),m))
    raw={k:{x for e in windows[k].edges for x in _bits(m[e])} for k in graph}
    varies={k:set().union(*generators(windows[k],m)) for k in graph}
    def overlaps(V):return sum(not V[a].isdisjoint(V[b]) for a,b in combinations(V,2))
    print("graph",i,len(graph),overlaps(raw),overlaps(varies),sum(map(len,graph.values()))//2,list(components(graph)),flush=True)
    answer,count,path,checks=minimize(windows,m)
    assert score(touches((-1,)+path,m))==answer
    fixed=Counter()
    for v in windows.values():
        if v.count==1:fixed.update(touches(v.first(),m))
    total=prod(windows[k].count for k in graph)
    used+=total
    assert used<=25000
    # Independent oracle. Compute full objective for each route.
    options=[[p for p,d in alternatives(windows[k],m)] for k in graph]
    counts=Counter()
    for words in product(*options):
        actual=assemble(windows,dict(zip(graph,words)))
        freq=Counter()
        for a,b in zip((-1,)+actual,actual):
            mask=m[a,b]
            while mask:
                bit=mask&-mask
                counts_so_far=freq[bit]
                freq[bit]=counts_so_far+1
                mask^=bit
        counts[sum(x*(x-1)//2 for x in freq.values())]+=1
    assert answer==min(counts) and count==counts[answer] and sum(counts.values())==total
    print("opt",i,forced,answer,count,checks,total,flush=True)
