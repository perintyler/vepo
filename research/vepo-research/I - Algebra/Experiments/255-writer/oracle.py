from itertools import product,combinations
from random import Random
from writer import abstract,assign,strongest,graph,verify
from synclabel import forbidden,color
from routecover import covers
from enrich import compatible,maximal,encode
from test_enrich import stages
rng=Random(255)
cases=trials=improved=0
for n in range(1,4):
    ps=[tuple(range(-1,j)) for j in range(n)]
    jobs=[(i,j) for j,row in enumerate(ps) for i in row]
    weights={e:rng.randrange(8) for e in jobs}
    paths={-1:[()]}
    for j,row in enumerate(ps):paths[j]=[p+((i,j),) for i in row for p in paths[i]]
    def sig(write,read):
        result=[]
        for p in paths[n-1]:
            r={(a,b) for a,b in combinations(p,2) if write[a]&read[b]}
            for y in p:r|={(x,z) for x in p for z in p if (x,y) in r and (y,z) in r}
            result.append(frozenset(r))
        return tuple(result)
    cheapest={}
    for k in range(2 if n==3 else 3):
        for choices in product(range(1<<k),repeat=2*len(jobs)):
            w=dict(zip(jobs,choices))
            r=dict(zip(jobs,choices[len(jobs):]))
            cheapest.setdefault(sig(w,r),k)
            trials+=1
    for values in product(range(4),repeat=len(jobs)):
        m=dict(zip(jobs,values))
        true=sig(m,m)
        pairs=sorted(covers(ps,m)[0])
        bad=forbidden(ps,m)[0]
        colors=color(graph(pairs,bad))[1]
        compact=assign(m,pairs,colors)
        full=strongest(ps,m)
        assert verify(pairs,bad,*compact) and sig(*compact)==true==sig(*full)
        # Two symmetric file labels always suffice. Enumerating one directed label
        # therefore decides whether two are necessary.
        opt=cheapest.get(true,2)
        assert opt==(2 if any(graph(pairs,bad)) else int(bool(pairs)))
        assert opt<=len(set(colors)) and (opt>1 or opt==len(set(colors)))
        _,adj=compatible(ps,m)
        clique=encode(jobs,maximal(adj))
        top,h,_=abstract(ps,weights,*full)
        for plan in (compact,(m,m),(clique,clique)):
            lo,height,_=abstract(ps,weights,*plan)
            assert h>=height and all(top[x]>=lo[x] for x in jobs)
        improved+=lo!=top
        cases+=1
print(cases,trials,improved)
for n in range(1,7):
    ps,m,w=stages(n)
    top,h,_=abstract(ps,w,*strongest(ps,m))
    print("stages",n,h)
    assert h==n
