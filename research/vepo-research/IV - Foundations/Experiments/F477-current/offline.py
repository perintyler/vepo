from collections import Counter
from itertools import combinations
from fractions import Fraction as F
units=0
def charge(n=1):
    global units
    assert units+n<=750000
    units+=n

def test(n,i,k,moved):
    charge(10*n)
    assert n%3==0 and i%3==k%3==1 and k>=i+3
    rows=[]
    for s in range(1,n+1,3):
        if moved and i<=s<k:
            rows.extend(((s,s+1,s+2),(s+1,s+2,s+3),(s+2,s+3,s+1)))
        else:
            rows.extend(((s,s+1,s+2),(s+1,s+2,s),(s+2,s,s+1)))
    changed=set()
    g=(k if moved else i)-1
    for t in (g,g+1):
        v=k if moved else i
        p=rows[t].index(v)
        rows[t]=tuple(i if e==v else e for e in rows[t])
        changed.add((t,p))
    assert Counter(sum(rows,()))=={e:3 for e in range(1,n+1)}
    assert all(len(set(row))==3 for row in rows)
    for base in range(0,n,3):
        for a,b in combinations(range(3),2):
            assert rows[base+a][b-1]!=rows[base+b][a]
    # Enumerate intervals by start cut. One bit per window, rows as bit sets.
    def signature(z):
        charge(z)
        mask=(1<<(n+2-z))-1
        return sum(mask<<(a*(n+1)-a*(a-1)//2+z-1-a) for a in range(z))
    from functools import cache
    @cache
    def site(x):return signature(x+(x>k))
    correction=signature(k+1)
    mixed=[]
    for t,row in enumerate(rows):
        a,b,c=(site(x)|(correction if (t,p) in changed else 0) for p,x in enumerate(row))
        mixed.append((a|b|c)^(a&b&c))
    total=sum(m.bit_count() for m in mixed)
    saved=sum((mixed[t]&mixed[t+1]&mixed[t+2]).bit_count() for t in range(0,n,3))
    return total,2*total-saved

for n in (54,108,216,432):
    i,k=n//6+1,7*n//9+1
    a,c=F(1,6),F(2,9)
    l=1-a-c
    for moved in (False,True):
        mass,cost=test(n,i,k,moved)
        m=2+2*(a if moved else c)*l
        f=F(10,3)+4*(a if moved else c)*l+(l/3 if moved else 0)
        assert abs(mass-n*n*m)<20*n and abs(cost-n*n*f)<30*n
        print(n,moved,mass,cost,m,f,round(mass/n**2,5),round(cost/n**2,5))
print('charged incl replay',2*units)
