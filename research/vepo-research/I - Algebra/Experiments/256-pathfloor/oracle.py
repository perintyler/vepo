from itertools import product
from pathfloor import cuts,expand,layered
from writer import abstract,strongest,verify
from routecover import covers
from synclabel import forbidden
count=good=0
# Three edge-jobs, all two-channel assignments.
ps=[(-1,),(-1,0)]
jobs=[(-1,0),(-1,1),(0,1)]
w=dict(zip(jobs,[2,1,3]))
for vals in product(range(4),repeat=3):
    m=dict(zip(jobs,vals))
    top=abstract(ps,w,*strongest(ps,m))[0]
    pairs,bad=covers(ps,m)[0],forbidden(ps,m)[0]
    for a in product(range(4),repeat=3):
        r=dict(zip(jobs,a))
        full=expand(ps,r,bad)
        for b in product(range(4),repeat=3):
            wr=dict(zip(jobs,b))
            if not verify(pairs,bad,wr,r):continue
            count+=1
            result,_=cuts(ps,w,top,wr,r)
            actual=abstract(ps,w,wr,r)[0]
            assert all(result.values())==(actual==top)
            assert verify(pairs,bad,full,r)
            wide=abstract(ps,w,full,r)[0]
            assert all(actual[e]<=wide[e]<=top[e] for e in jobs)
            good+=actual==top
            assert count<=200000
print("tiny",count,good,flush=True)
for k in range(1,7):
    ps,m,w,p,q=layered(k)
    bad=forbidden(ps,m)[0]
    req=covers(ps,m)[0]
    top=abstract(ps,w,*strongest(ps,m))[0]
    assert all(top[b]==t.bit_count() for t,b in q.items())
    for full in [False,True]:
        r=dict.fromkeys(m,0)
        for t,b in q.items():r[b]=1<<(t-1) if full else t
        wr=expand(ps,r,bad)
        assert verify(req,bad,wr,r)
        test,_=cuts(ps,w,top,wr,r)
        assert sum(map(bool,test.values()))==(len(q) if full else k)
    for a,b in product(q,repeat=2):
        if a>=b:continue
        intersection=a&b
        common=max([0]+[w[p[intersection or 1,i]] for i in range(k) if intersection>>i&1])
        assert common<max(top[q[a]],top[q[b]])
    print("layered",k,len(q),len(m),len(req),flush=True)
ps=[(-1,),(-1,),(0,1),(2,)]
m={(-1,0):1,(-1,1):2,(0,2):0,(1,2):0,(2,3):3}
w={a:int(bool(v)) for a,v in m.items()}
top=abstract(ps,w,*strongest(ps,m))[0]
extra=loss=0
for x,y,z in product(range(8),repeat=3):
    if not(x&z and y&z):continue
    wr=dict.fromkeys(m,0)
    r=wr.copy()
    wr[-1,0]=x
    wr[-1,1]=y
    r[2,3]=z
    full=abstract(ps,w,wr,r)[0]==top
    assert full==all(cuts(ps,w,top,wr,r)[0].values())
    extra+=1
    loss+=not full
assert count+extra<=200000 and loss
print("fork",extra,loss)
