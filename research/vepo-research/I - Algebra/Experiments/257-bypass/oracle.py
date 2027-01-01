from bypass import bypass,channels,two
from writer import abstract,strongest,verify
from routecover import covers
from synclabel import forbidden
from pathfloor import cuts,expand
from itertools import product,combinations_with_replacement
from random import Random
rng=Random(257)
cases=changes=0
def test(ps,m):
    global cases,changes
    w={e:rng.randrange(8) for e in m}
    good=abstract(ps,w,*strongest(ps,m))[:2]
    assert good==abstract(ps,w,*two(m))[:2]
    changes+=good!=abstract(ps,w,m,m)[:2]
    cases+=1
for n in (1,2,3):
    ps=[list(range(-1,j)) for j in range(n)]
    jobs=[(i,j) for j,row in enumerate(ps) for i in row]
    for ms in product(range(4),repeat=len(jobs)):test(ps,dict(zip(jobs,ms)))
print("tiny",cases,changes,flush=True)
for n in (6,10,14):
    for _ in range(500):
        ps=[[i for i in range(-1,j) if i==j-1 or rng.random()<.25] for j in range(n)]
        test(ps,{(i,j):rng.randrange(4) for j,row in enumerate(ps) for i in row})
print("total",cases,changes,flush=True)
ps=[(-1,), (-1,), (0, 1), (2,), (3,), (4,)]
jobs=[(i,j) for j,row in enumerate(ps) for i in row]
m=dict(zip(jobs,(1,2,1,2,1,2,3)))
w=dict(zip(jobs,(2,2,2,2,1,1,1)))
req=covers(ps,m)[0]
bad=forbidden(ps,m)[0]
top=abstract(ps,w,*strongest(ps,m))[0]
assert top==abstract(ps,w,*two(m))[0]
assert verify(req,bad,*two(m))
count=valid=0
for x,y in combinations_with_replacement(range(1<<len(jobs)),2):
    r={e:((x>>i)&1)|((y>>i)&1)<<1 for i,e in enumerate(jobs)}
    wr=expand(ps,r,bad)
    count+=1
    if verify(req,bad,wr,r):
        assert not all(cuts(ps,w,top,wr,r)[0].values())
        valid+=1
assert valid
print("fork",count,valid,flush=True)
for n in (1,2,3,4,8,12,16,24):
    g=bypass(n)
    assert g.check_snapshots()==0
    ps,m,w=g.parents,g.masks,g.weights
    req=covers(ps,m)[0]
    bad=forbidden(ps,m)[0]
    top=abstract(ps,w,*strongest(ps,m))[0]
    for precise in (False,True):
        plan=channels(g,precise)
        assert verify(req,bad,*plan)
        assert all(cuts(ps,w,top,*plan)[0].values())==precise
        assert (abstract(ps,w,*plan)[0]==top)==precise
    a=[e for e,(t,i) in g.roles.items() if t=='A' and top[e]==2]
    b=[e for e,(t,i) in g.roles.items() if t=='B' and top[e]==4]
    d=[e for e,(t,i) in g.roles.items() if t=='D' and top[e]==0]
    assert len(a)==len(b)==len(d)==n
    for i in range(n):
        assert (a[i],d[i]) in req
        assert all((a[i],b[j]) in bad for j in range(n) if j!=i)
        assert all((e,d[i]) in bad for e,(t,j) in g.roles.items() if t=='H' and j==i and e[1]==d[i][0])
    print("bypass",n,len(m),len(req),len(bad),flush=True)
