from fractions import Fraction as Q
from itertools import combinations,product
units=0
def charge(c):
    global units
    assert units+c<=600000
    units+=c
def rank(rows):
    piv={}
    for v in rows:
        while v:
            i=v.bit_length()-1
            if i not in piv:
                piv[i]=v
                break
            v^=piv[i]
    return len(piv)
def test(n,g):
    charge((1<<n)*(len(g)+n+2))
    def core(s):
        r=0
        for p in g:
            if p&s==p:
                r|=p
        return r
    tot=match=0
    for k in range(n+1):
        sets=[s for s in range(1<<n) if s.bit_count()==k]
        groups={core(s) for s in sets}
        parts=groups-{0}
        charge(len(groups)*len(sets)*2)
        rows=[sum(1<<i for i,s in enumerate(sets) if t&s==t) for t in parts]
        assert rank(rows)==len(parts)
        assert rank(rows+[(1<<len(sets))-1])==len(groups)
        if 0 in groups:
            match=k
        tot+=len(groups)
    return match,tot
for n in range(1,5):
    es=[(1<<i)+(1<<j) for i,j in combinations(range(n),2)]
    for use in product((0,1),repeat=len(es)):
        test(n,[e for e,b in zip(es,use) if b])
for n in range(3,9):
    g=[(1<<i)+(1<<j) for i,j in combinations(range(n),2)]
    cycle=[(1<<i)+(1<<((i+1)%n)) for i in range(n)]
    print(n,*[test(n,e) for e in ([],g,cycle,g[:n-1])])
for y in product((-1,1),repeat=3):
    charge(10)
    mass=sum(Q(1,32) for i,j in combinations(range(3),2) if y[i]==y[j])*2+Q(1,32)
    iid=sum(Q(1,2)*Q(2+a*x,4)*Q(2+b*x,4)*Q(2+c*x,4) for a,b,c in [y] for x in (-1,1))
    assert iid==mass
print('units',units)
