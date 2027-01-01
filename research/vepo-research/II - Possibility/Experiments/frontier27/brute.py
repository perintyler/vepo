from frontier import *
from itertools import product as tuples
from random import Random
def brute(g,up,off,x):
    n=len(g)
    f=[(i,j) for i in range(n) for j in bits(up[i])]
    out=[]
    for states in tuples((0,1,2),repeat=n):
        l=sum(1<<i for i,v in enumerate(states) if v==1)
        h=sum(1<<i for i,v in enumerate(states) if v)
        if off&h or (x is not None and (l&~x or x&~h)): continue
        if any(i!=j and h>>i&1 and not l>>j&1 for i,j in f): continue
        score=sum(a for i,a in enumerate(g) if l>>i&1 or (a<0 and h>>i&1))
        merge(out,(l^h).bit_count(),score,1,l|(h<<n))
    return out

def check(g,edges,rng):
    n=len(g)
    up=[1<<k for k in range(n)]
    for i,j in edges: up[i]|=1<<j
    for k in range(n):
        for i in range(n):
            if up[i]>>k&1: up[i]|=up[k]
    feasible=[x for x in range(1<<n) if all(not x>>i&1 or x>>j&1 for i,j in edges)]
    x=rng.choice(feasible)
    off=rng.getrandbits(n)&~x
    for anchor,forbidden in [(None,0),(x,0),(None,off),(x,off)]:
        ans=solve(g,up,anchor,forbidden)
        expected=brute(g,up,forbidden,anchor)
        assert ans==expected
        pareto,hull=shape(ans)
        for i in pareto:
            # Comparing all rational slopes, with ties included.
            valid=all((ans[i][0]-ans[a][0])*(b-i)>=(ans[b][0]-ans[i][0])*(i-a)
                      for a in range(i) for b in range(i+1,len(ans)))
            assert valid==(i in hull)
    return solve(g,up)

rng=Random(234)
cases=menus=0
for n in range(1,8):
    for _ in range(13):
        check([rng.randrange(-5,6) for i in range(n)],[(i,j) for i in range(n) for j in range(n) if rng.randrange(6)==0],rng)
        cases+=1
        menus+=4*3**n
for g,f in [([0]*3+[-1]*2,[(i,j) for i in range(3) for j in (3,4)]),([0,1,1,1],[(0,k) for k in (1,2,3)])]:
    ans=check(g,f,rng)
    print('small',ans,shape(ans))
    cases+=1
    menus+=4*3**len(g)
print('cases',cases,'menus',menus)
