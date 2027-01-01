import json
from pathlib import Path
from portfolio import parse,check
from triples import triples
from crosscost import score,touches
d=Path(__file__).parent.parent/'264-portfolio'
s,p=[json.loads((d/(x+'.json')).read_text()) for x in ('workflow','program')]
ps,m,w,t=parse(s)
assert check(s,p)['routes']==21384
from deadlines import compile_caps
from charges import prune
nodes,roots,_=compile_caps(ps,m,w,[(a,b) for a,b,n in p['frontier']])
def sample(r):
    path=[]
    while r>1:
        (u,v),r=nodes[r][1][0]
        path.append(v)
    return tuple(reversed(path))
seeds=[sample(r) for r in roots]+[prune(m)[1][1][1:]]
rows,stats=triples(ps,m,w,incumbents=seeds)
print(stats,len(rows))
for r in rows:
    path=(-1,)+r.path
    es=list(zip(path,path[1:]))
    assert r.pairs==score(touches(path,m)) and sum(w[e] for e in es)==r.work
    times=[]
    for i,e in enumerate(es):
        times.append(w[e]+max((times[j] for j in range(i) if m[es[j]]&m[e]),default=0))
    assert r.span==max(times)
    print(r[:3])
points={r[:2] for r in rows}
assert sorted(x for x in points if not any(y!=x and y[0]<=x[0] and y[1]<=x[1] for y in points))==[(a,b) for a,b,n in p['frontier']]
assert min(r.pairs for r in rows)==16296
