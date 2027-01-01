from itertools import combinations
n=6
edges=list(combinations(range(n),2))
full=(1<<len(edges))-1
ideal=[sum(1<<k for k,(a,b) in enumerate(edges) if a<=i<b) for i in range(n-1)]
star=[sum(1<<k for k,p in enumerate(edges) if v in p) for v in range(n)]
units=(n-1)*n*(1<<(n-1))*(3*n*(n-1)+100)+50000
assert units<=750000
def possible(obs,reads):
    return {(v,t) for v in range(n) for t in range(n-1)
            if not (obs^ideal[t])&reads&~star[v]}
def discovery(obs):
    reads=star[0]
    root=[int(bool(obs&(1<<i))) for i in range(n-1)]
    if not root[-1]:return [0,1,n-1],reads
    for i in range(1,n-1):
        if root[i-1]>root[i]:return [0,i,i+1],reads
    t=root.index(1)
    for k,(a,b) in enumerate(edges):
        if a==0:continue
        reads|=1<<k
        if (obs^ideal[t])>>k&1:return [0,a,b],reads
    return [],reads
def run(obs):
    witness,reads=discovery(obs)
    for v in witness:reads|=star[v]
    assert possible(obs,reads)==possible(obs,full)
    return reads.bit_count()
seen=set()
for p in ideal:
    bad=0
    for s in star:
        z=s
        while True:
            obs=z^p
            if obs not in seen:
                seen.add(obs)
                if obs not in ideal:bad+=int(run(obs)<len(edges))
                else:assert run(obs)==len(edges)
            if not z:break
            z=(z-1)&s
savings=[len(edges)-run(x) for x in sorted(seen)]
print("distinct promised arrays",len(seen),"strict savings",sum(x>0 for x in savings),"largest saved",max(savings))
for k,(a,b) in enumerate(edges):
    v=next(i for i in range(1,n-1) if i!=a and i!=b)
    original=ideal[v-1]
    shifted=ideal[v]
    assert original^shifted==star[v]
    assert all((original^shifted^(1<<k))&~s for s in star)
print("all omitted edge witnesses",len(edges),"units",units)
