from peel import Data
from pathlib import Path
from products import bits
from collections import Counter
from itertools import accumulate
from operator import or_
import json
base=Path(__file__).resolve().parent.parent
data=json.loads((base/'transfer139'/'results.json').read_bytes())

def projected(n,allowed):
    # All rank supports via a tensor of two by two transforms over (OR, shift).
    P=list(map(int,allowed))
    for i in range(n):
        b=1<<i
        for j in range(1<<n):
            if j&b:
                a,y=P[j^b],P[j]
                P[j^b],P[j]=a|y,a|(y<<1)
    return P
def holes(n,cost,L):
    Q=projected(n,(v<L for v in cost))
    return [(m,i) for m,r in enumerate(Q) for i in range(m.bit_count()+1) if not r>>i&1]
def dp(n,cost):
    k=1<<n
    lower=[0]*k
    for x in range(1,k):lower[x]=max(cost[x],min(lower[x^b] for b in bits(x)))
    L=lower[-1]
    ways=[1]+[0]*(k-1)
    area=[0]+[10**10]*(k-1)
    ties=[1]+[0]*(k-1)
    for x in range(1,k):
        if cost[x]<=L:
            ways[x]=sum(ways[x^b] for b in bits(x))
            area[x]=cost[x]+min(area[x^b] for b in bits(x))
            ties[x]=sum(ties[x^b] for b in bits(x) if area[x]==cost[x]+area[x^b])
    order=[]
    x=k-1
    while x:
        j=min(bits(x),key=lambda b:area[x^b])
        x^=j
        order.append(j)
    return L,ways[-1],area[-1],ties[-1],order[::-1]
def run():
    for tag,r in data.items():
        raw=r['graph']
        n=raw[-1]
        if n>17:continue
        f=Data(raw)
        costs=[f.cost(x) for x in range(1<<n)]
        assert len(costs)*(len(f.old)+len(f.new))<40000000
        L,count,total,ties,p=dp(n,costs)
        assert sum(f.concrete(x) for x in accumulate(p,or_))==total
        missing=holes(n,costs,L)
        assert projected(n,[v<=L for v in costs])==[(2<<m.bit_count())-1 for m in range(1<<n)]
        print(tag,n,L,count,total,ties,[(b.bit_length()) for b in p],flush=True)
        print('holes',len(missing),min(((m.bit_count(),k,m) for m,k in missing),default=None),[(m,k) for m,k in missing if m==f.U],flush=True)
        for rev in [False,True]:
            g=Data(raw,rev)
            print('cut',rev,g.peel(True),g.work)
if __name__=='__main__':run()
