from itertools import combinations,product
from math import comb,prod
def grids(L):
    return [sorted(set(range(0,h,6))|{h}) for h in (4*L+6,4*L+4,6*L+6,6*L+2)]
def paths():
    for a in combinations(range(12),4):
        for b in combinations(sorted(set(range(12))-set(a)),4):
            c=sorted(set(range(12))-set(a)-set(b))
            if a[0]%2 or b[0]%2!=1 or c[0]%2:continue
            if not all(j-i in (1,3,5) for group in (a,b,c) for i,j in zip(group,group[1:])):continue
            u=[None]*12
            for name,group in enumerate((a,b,c)):
                for i,t in enumerate(group):u[t]=4*name+i
            yield tuple(u)

def chainword(L,reverse):
    w=[]
    d=[0]*4
    for j in range(2*L+2):
        q=0 if j==0 else 2 if j==2*L+1 else 2+((j>L)^reverse)
        for i in range(4):
            for _ in range(2+2*(q==i)):
                w.append((i,d[i]));d[i]+=1
    assert d==[4*L+6,4*L+4,6*L+6,6*L+2]
    for s in range(4):
        loc=[j for j,x in enumerate(w) if x[0]==s]
        assert all(y-x in (1,3,5,7,9) for x,y in zip(loc,loc[1:]))
    return w

if __name__=='__main__':
    tests=[1,2,4,8,12]
    count=comb(12,4)*comb(8,4)
    cap=count+sum(prod(map(len,grids(L))) for L in tests)
    assert cap<=110000
    print('reserved',cap)
    words=list(paths())
    candidates={frozenset(w[:i]) for w in words for i in range(1,12)}
    print('paths',len(words),'possible proper prefixes',len(candidates))
    for L in tests:
        a,b=[chainword(L,r) for r in range(2)]
        assert set(a[::2])==set(b[::2])
        def arcs(w):
            return {(u,v) for d in range(1,10,2) for u,v in zip(w,w[d:])}
        common=arcs(a)&arcs(b)
        for t in product(*grids(L)):
            count+=1
            assert count<=cap
            if any(t[x[0]]<=x[1] and t[y[0]]>y[1] for x,y in common):continue
            assert all(all(t[i]>k for i,k in w[:sum(t)]) for w in (a,b))
        middle=10*(L+1)
        delta=sum(x[0]==2 for x in a[:middle])-sum(x[0]==2 for x in b[:middle])
        assert delta==2*L
        print('grid',L,len(a),prod(map(len,grids(L))),delta)
    print('total',count)
