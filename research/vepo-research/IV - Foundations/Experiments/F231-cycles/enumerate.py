from itertools import permutations,product,combinations
from functools import cache
ops=0
def step(n=1):
    global ops
    assert ops+n<=320000
    ops+=n
def test(N,arcs):
    full=(1<<N)-1
    prev=[sum(1<<i for i,j in arcs if j==v) for v in range(N)]
    # Enumerate ideals of the two-level poset. A cut reverses paired coordinates.
    feasible={}
    for x in range(1<<N):
        allowed=sum(1<<i for i,p in enumerate(prev) if p&x==p)
        y=allowed
        while True:
            z=x|(y<<N)
            feasible[z]=y&~x
            if not y:break
            y=(y-1)&allowed
    step(len(feasible))
    direct=set(feasible.values())
    # all reversals visited along any legal path
    paths={0:{0}}
    for m in sorted(feasible):
        if m:
            paths[m]={a|feasible[m] for i in range(2*N) if m>>i&1 for a in paths.get(m^(1<<i),())}
    words=paths[(1<<(2*N))-1]
    for S in range(full+1):
        step()
        assert (S in direct)==all(not (S>>i&1 and S>>j&1) for i,j in arcs)
        rem=S
        while rem:
            new=rem&sum(1<<i for i in range(N) if prev[i]&rem)
            if new==rem:break
            rem=new
        assert (S in words)==(rem==0)
    return len(direct),len(words)
for n in range(1,5):
    E=list(permutations(range(n),2))
    counts=0
    for mask in range(1<<len(E)):
        # retain only lexicographically first relabeling
        arcs=tuple(e for i,e in enumerate(E) if mask>>i&1)
        step()
        if any(tuple(sorted((p[i],p[j]) for i,j in arcs))<arcs for p in permutations(range(n))):continue
        test(n,arcs)
        counts+=1
    print(n,counts,ops)
