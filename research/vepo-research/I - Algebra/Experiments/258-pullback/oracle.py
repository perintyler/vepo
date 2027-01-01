from pullback import floors
from writer import strongest,abstract
from test_pullback import escape
from bypass import bypass
from random import Random
from itertools import product
rng=Random(258)
cases=visits=gain=miss=0
def check(ps,m,w):
    global cases,visits,gain,miss
    t,h,_=floors(ps,m,w)
    l,z,_=abstract(ps,w,*strongest(ps,m))
    assert z<=h and all(l[e]<=t[e] for e in m)
    paths={-1:[()]}
    exact={}
    oracle={}
    for j,row in enumerate(ps):
        paths[j]=[]
        for i in row:
            e=i,j
            choices=[]
            actual=[]
            for p in paths[i]:
                live=m[e]
                score=0
                for a,end in reversed(p):
                    if m[a]&live:
                        live|=m[a]
                        score=max(score,oracle[a]+w[a])
                choices.append(score)
                start=max((end for a,end in p if m[e]&m[a]),default=0)
                actual.append(start)
                paths[j].append(p+((e,start+w[e]),))
            oracle[e]=min(choices)
            exact[e]=min(actual)
    assert t==oracle and all(t[e]<=exact[e] for e in t)
    assert h==min(max(t[a]+w[a] for a,_ in p) for p in paths[j])
    visits+=len(paths[j])
    assert visits<=1000000
    cases+=1
    gain+=l!=t
    miss+=t!=exact
for n in range(1,4):
    ps=[tuple(range(-1,j)) for j in range(n)]
    jobs=[(i,j) for j,row in enumerate(ps) for i in row]
    for vals in product(range(4),repeat=len(jobs)):check(ps,dict(zip(jobs,vals)),{e:rng.randrange(8) for e in jobs})
print(cases,visits,gain,miss)
for n in (5,8,10):
    for _ in range(300):
        ps=[[i for i in range(-1,j) if i==j-1 or rng.random()<.35] for j in range(n)]
        m={(i,j):rng.randrange(8) for j,row in enumerate(ps) for i in row}
        check(ps,m,{e:rng.randrange(8) for e in m})
print(cases,visits,gain,miss)
for n in (1,2,4,8,12):
    g=bypass(n)
    check(g.parents,g.masks,g.weights)
    g,_=escape(n)
    check(g.parents,g.masks,g.weights)
print(cases,visits,gain,miss)
