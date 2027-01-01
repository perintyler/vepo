from rankcuts import *
for tag,r in data.items():
    f=Data(r['graph'])
    if f.n>17:continue
    cost=[f.cost(x) for x in range(1<<f.n)]
    P=dp(f.n,cost)[0]
    measures=[]
    steps=0
    for b in bits(f.U):
        # Pareto front of two successive costs at a mandatory flip.
        rows=sorted(set((cost[x],cost[x|b]) for x in range(f.U+1) if not x&b))
        front=[]
        for u,v in rows:
            if not front or v<front[-1][1]:front.append((u,v))
        steps+=len(front)*101
        assert steps<=32000000
        dual,j=max((min(j*u+(100-j)*v for u,v in front),j) for j in range(101))
        best=min(max(x,y) for x,y in front)
        assert (dual+99)//100<=best<=P
        measures.append((best,dual,b.bit_length(),j,front))
    print(tag,P,max(measures),steps)
