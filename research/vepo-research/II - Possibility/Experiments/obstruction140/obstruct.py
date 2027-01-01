from rankcuts import *
from itertools import combinations
def prism():
    pairs=[(i,j,3) for k in (0,3) for i,j in combinations(range(k,k+3),2)]+[(i,i+3,4) for i in range(3)]
    return [sum(w for i,j,w in pairs if (x>>i)&1!=(x>>j)&1) for x in range(64)]
def rankbest(n,cost,peak):
    low,high=0,peak
    while low<high:
        j=(low+high+1)//2
        if holes(n,cost,j):low=j
        else:high=j-1
    return low
def shrink(n,cost,L,order,w):
    valid=[i for i,v in enumerate(cost) if v<L]
    mask=(1<<n)-1
    def project(m):
        w['projections']+=len(valid)
        assert w['projections']<=40000000
        rows={x&m for x in valid}
        reach={0}
        queue=[0]
        while queue:
            x=queue.pop()
            if x==m:return None
            for j in bits(x^m):
                w['steps']+=1
                assert w['steps']<=32000000
                u=x|j
                if u in rows and u not in reach:
                    reach.add(u)
                    queue.append(u)
        return rows,reach
    for b in order:
        if project(mask^b)!=None:mask^=b
    rows,reach=project(mask)
    forbid={x|b for x in reach for b in bits(mask^x) if x|b not in reach}
    assert not forbid&rows
    return mask,reach,forbid
if __name__=='__main__':
    for n,cost in [(6,prism())]+[(r['graph'][-1],list(map(Data(r['graph']).cost,range(1<<r['graph'][-1])))) for tag,r in data.items() if tag in ('126','222')]:
        L=dp(n,cost)[0]
        print(n,L,rankbest(n,cost,L))
        w=Counter()
        for p in (list(bits((1<<n)-1)),list(bits((1<<n)-1))[::-1]):
            m,R,F=shrink(n,cost,L,p,w)
            print('core',m,m.bit_count(),len(R),len(F),'reach',sorted(R)[:32],'forbid',sorted(F)[:32],w)
        if n==6:
            assert L==14 and rankbest(n,cost,L)==12
            for val in set(cost):
                P=projected(n,(x<=val for x in cost))
                assert P==[sum(1<<k for k in {(x&m).bit_count() for x in range(64) if cost[x]<=val}) for m in range(64)]
