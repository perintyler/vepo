from fractions import Fraction as F
from collections import Counter
from itertools import combinations
units=0
def charge(n):
    global units
    assert units+n<=700000
    units+=n
for n in (54,108,216,432):
    def signature(z):
        charge(z)
        mask=(1<<(n+2-z))-1
        return sum(mask<<(a*(n+1)-a*(a-1)//2+z-1-a) for a in range(z))
    signatures=[0]+[signature(i) for i in range(1,n+2)]
    for a,c in ((F(1,6),F(2,9)),(F(2,9),F(5,18))):
        i=int(a*n)+1
        k=n-int(c*n)+1
        l=1-a-c
        print(n,i,k)
        for profile in ('first','inner','outer'):
            charge(10*n)
            rows=[]
            for s in range(1,n+1,3):
                if profile=='first' or profile=='inner' and not i<=s<k:
                    labels=['012','120','201']
                elif profile=='outer' and i<=s<k:
                    labels=['123','231','312']
                elif profile=='inner':
                    labels=['012','123','231']
                else:
                    labels=['012','120','231']
                rows.extend([[(s+int(d)-1)%n+1 for d in g] for g in labels])
            group=i if profile=='first' else k
            repeated=set()
            for r in (group-1,group):
                pos=rows[r].index(group)
                rows[r][pos]=i
                repeated.add((r,pos))
            assert Counter(sum(rows,[]))=={s:3 for s in range(1,n+1)}
            assert all(len(set(row))==3 for row in rows)
            for g in range(0,n,3):
                for x,y in combinations(range(3),2):
                    assert rows[g+x][y-1]!=rows[g+y][x]
            mixed=[]
            for t,row in enumerate(rows):
                x,y,z=(signatures[e+(e>k)]|(signatures[k+1] if (t,p) in repeated else 0) for p,e in enumerate(row))
                mixed.append((x|y|z)^(x&y&z))
            mass=sum(m.bit_count() for m in mixed)
            cost=2*mass-sum((mixed[t]&mixed[t+1]&mixed[t+2]).bit_count() for t in range(0,n,3))
            target=F(10,3)+4*l*(c if profile=='first' else a)+{'first':0,'inner':l,'outer':1-l}[profile]/3
            print(profile,mass,cost,round(cost/n**2,6),round(float(target),6))
            assert abs(cost-n*n*target)<=30*n
print('charged incl replay',2*units)
