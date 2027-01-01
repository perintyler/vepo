from itertools import product,combinations
from random import Random
from enrich import compatible,encode,extend,maximal
from floors import starts
from synclabel import forbidden,covers
from test_enrich import stages
rng=Random(254)
count=improved=0
for n in range(1,4):
    ps=[tuple(range(-1,j)) for j in range(n)]
    jobs=[(i,j) for j,row in enumerate(ps) for i in row]
    w={e:rng.randint(1,10) for e in jobs}
    for ms in product(range(4),repeat=len(jobs)):
        m=dict(zip(jobs,ms))
        _,adj=compatible(ps,m)
        opts=[s for s in range(1,1<<len(jobs)) if all(not s>>i&1 or not s&~(a|1<<i) for i,a in enumerate(adj))]
        best=maximal(adj)
        assert sorted(best)==[s for s in opts if not any(s!=t and not s&~t for t in opts)]
        top=encode(jobs,best)
        greedy=extend(jobs,adj,m)
        a,b,c=[starts(jobs,x,w) for x in (m,greedy,top)]
        assert all(a[i]<=b[i]<=c[i] for i in a)
        assert set(covers(ps,top)[0])==set(covers(ps,m)[0])
        assert forbidden(ps,top)[0]==forbidden(ps,m)[0]
        improved+=a!=c
        count+=1
print(count,improved,flush=True)
for n in range(1,6):
    ps,m,w=stages(n)
    jobs,adj=compatible(ps,m)
    best=maximal(adj,limit=20000)
    lo=starts(jobs,encode(jobs,best),w)
    h={-1:[(0,0)]}
    for j,row in enumerate(ps):
        h[j]=[]
        for i in row:
            for t in h[i]:
                end=max((t[k] for k in range(2) if m[i,j]>>k&1),default=0)+w[i,j]
                h[j].append(tuple(end if m[i,j]>>k&1 else t[k] for k in range(2)))
    assert min(map(max,h[j]))==n
    print(n,len(best),len(h[j]),min(map(max,h[j])),max(lo[i]+w[e] for i,e in enumerate(jobs)))
