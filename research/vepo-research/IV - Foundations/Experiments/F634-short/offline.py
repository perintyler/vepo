from math import comb
from itertools import combinations
grid=range(1,14)
units=10000+sum(2*((4*D+2)*comb(4*D+1,2)+3*(4*D+2)**2) for D in grid)
assert units<=750000,units
for D in grid:
    N=4*D+1
    edges={(i,(i+t)%N) for i in range(N) for t in range(D+1,2*D+1)}
    edges.update((i*D%N,(i+1)*D%N) for i in range(0,N,2))
    def deficient():
        adj=[0]*(N+1)
        for a,b in edges:
            assert a!=b and not (adj[a]>>b)&1
            adj[a]|=1<<b
            adj[b]|=1<<a
        bad=[]
        for a,b in combinations(range(1,N+1),2):
            I=(1<<b)-(1<<a)
            if not any((row&(~I if a<=v<b else I)).bit_count()>=2*D+1 for v,row in enumerate(adj)):
                bad.append((a,b))
        return bad
    B=((2*D+1)*N+1)//2
    assert len(edges)==B
    before=deficient()
    assert before==[(D+1,3*D+1)],(D,before)
    edges.add((2*D,N))
    assert len(edges)==B+1 and not deficient()
    print(D,B+1,before)
print("units",units)
