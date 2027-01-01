from tomography import reconstruct
from random import Random
rng=Random(137)
for n in [32,128,256]:
    allpairs=[(i,j) for i in range(n) for j in range(i+1,n)]
    for name,edges in [('none',[]),('chain',[(i,i+1) for i in range(n-1)]),
                       ('scatter',rng.sample(allpairs,n-1)),('dense',allpairs)]:
        cnt=[[0]*(n+1) for _ in range(n+1)]
        for i,j in edges:cnt[i+1][j]=1
        for a in range(1,n+1):
            for b in reversed(range(n)):
                cnt[a][b]+=cnt[a-1][b]+cnt[a][b+1]-cnt[a-1][b+1]
        def ask(a,b):return cnt[a][a]+cnt[b][b]-cnt[a][b]
        z=reconstruct(n,ask)
        assert z.edges==tuple((i,j,1) for i,j in sorted(edges))
        print(n,name,len(edges),z.queries,(n+1)*(n+2)//2)
