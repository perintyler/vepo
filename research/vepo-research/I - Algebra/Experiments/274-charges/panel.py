import json
from pathlib import Path
from portfolio import parse,check
from charges import prune
from residual import compile_routes,TooWide
from distinct import distinct
from crosscost import score,touches
d=Path(__file__).parent.parent/'264-portfolio'
s,p=[json.loads((d/(x+'.json')).read_text()) for x in ('workflow','program')]
ps,m,w,t=parse(s)
assert check(s,p)['routes']==21384
inc=compile_routes(p['modes'][0],m).best()[1]
print('start',len(m),score(touches(inc,m)))
stats={}
edges,best,trace=prune(m,incumbent=inc,stats=stats)
for row in trace:print(row)
print(stats,flush=True)
assert stats['inner']<=10000000
try:
    machine=compile_routes(edges,m,6)
except TooWide as e:
    print('abstain',e.args)
else:
    q=distinct(machine,limit=10000)
    print('exact',max(map(len,machine.states.values())),q.cost,q.size,q.runs)
    assert score(touches(q.select(0),m))==q.cost<=best[0]
    from collections import Counter
    from progress import _bits
    pairs=Counter()
    for i in range(q.size):
        word=q.select(i)
        assert score(touches(word,m))==q.cost
        work=span=0
        clocks={}
        for e in zip(word,word[1:]):
            work+=w[e]
            end=w[e]+max((clocks.get(f,0) for f in _bits(m[e])),default=0)
            span=max(span,end)
            for f in _bits(m[e]):clocks[f]=end
        pairs[work,span]+=1
        assert any(x<=work and y<=span and (x,y)!=(work,span) for x,y,n in p['frontier'])
    print(sorted(pairs.items()))
    print(p['frontier'])
