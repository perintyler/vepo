from portfolio import optimize, check
from random import Random
from itertools import product
from collections import Counter
rng=Random(264)
ok=no=ties=0
def test(ps,m,w,t):
    global ok,no,ties
    def names(k):return [str(i) for i in range(3) if k>>i&1]
    spec={"jobs":[[[i,w[i,j],names(m[i,j])] for i in row] for j,row in enumerate(ps)],"target":names(t)}
    paths={-1:[()]}
    for j,row in enumerate(ps):paths[j]=[p+((i,j),) for i in row for p in paths[i]]
    values={}
    for p in paths[len(ps)-1]:
        finish=[]
        mask=0
        for j,e in enumerate(p):
            finish.append(w[e]+max((finish[i] for i,a in enumerate(p[:j]) if m[e]&m[a]),default=0))
            mask|=m[e]
        if mask==t:values[p]=sum(w[e] for e in p),max(finish)
    if not values:
        try:optimize(spec)
        except ValueError as exc:assert str(exc)=="no feasible route"
        else:raise AssertionError
        no+=1
        return
    best={p for p,(c,h) in values.items() if not any(x<=c and y<=h and (x<c or y<h) for x,y in values.values())}
    result=optimize(spec)
    status=check(spec,result)
    assert status["routes"]==len(best)
    freq=Counter(values[p] for p in best)
    assert result['frontier']==[[a,b,n] for (a,b),n in sorted(freq.items())]
    sets=[set(map(tuple,r)) for r in result["modes"]]
    assert {p for p in paths[len(ps)-1] if any(set(p)<=s for s in sets)}==best
    ok+=1
    ties+=len(best)>len(freq)
for n in (1,2):
    ps=[list(range(-1,j)) for j in range(n)]
    edges=[(i,j) for j,row in enumerate(ps) for i in row]
    for vals in product(range(4),repeat=len(edges)):
        for t in range(4):
            test(ps,dict(zip(edges,vals)),{e:rng.randrange(5) for e in edges},t)
for n in (3,4,5):
    for _ in range(400):
        ps=[[i for i in range(-1,j) if i==j-1 or rng.random()<.55] for j in range(n)]
        m={(i,j):rng.randrange(8) for j,row in enumerate(ps) for i in row}
        test(ps,m,{e:rng.randrange(7) for e in m},rng.choice([7,rng.randrange(8)]))
print(ok,no,ties)
