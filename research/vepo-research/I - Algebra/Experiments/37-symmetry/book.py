from collections import Counter
from fractions import Fraction
from itertools import permutations
from math import comb

target=Fraction(602,729)
stats=Counter()


def histories(a):
    out={15:1}
    for _ in range(a):
        counts=Counter()
        for m,c in out.items():
            for i in range(4):
                counts[m & ~(1<<i)] += c
        out=counts
    assert sum(out.values())==4**a
    return out


def counts(n):
    for i in range(n+1):
        for j in range(n-i+1):
            for k in range(n-i-j+1):
                yield i,j,k,n-i-j-k


def table(a,n):
    first=histories(a)
    for t in counts(n):
        stats['vectors']+=1
        assert stats['vectors']<=1000000
        f=[comb(sum(t[i] for i in range(4) if not m>>i&1),8-a) for m in range(16)]
        for i in range(4):
            for m in range(16):
                if m>>i&1:
                    f[m]=f[m^(1<<i)]-f[m]
        yield t,tuple(f[m]*first[m] for m in first)


def joint(a,n):
    rows=list(table(a,n))
    whole=set(v for t,v in rows)
    sortedfirst=set(v for t,v in rows if list(t)==sorted(t))
    stats['steps']+=len(whole)*len(sortedfirst)
    assert stats['steps']<=12000000
    return Fraction(max(sum(map(max,x,y)) for x in sortedfirst for y in whole),4**a*comb(n,8-a))


def partitions():
    ms=list(histories(2))
    assert len(ms)==10
    maps=[]
    for perm in permutations(range(4)):
        maps.append([ms.index(sum(1<<perm[i] for i in range(4) if m>>i&1)) for m in ms])
    def canon(c):
        return min(sum(1<<p[i] for i in range(10) if c>>i&1) for p in maps)
    reps={c:canon(c) for c in range(1024)}
    assert all(reps[v]==v for v in reps.values())
    return reps


def separate(n,reps):
    arms={r:[j for j in range(10) if r>>j&1] for r in set(reps.values())}
    best={c:0 for c in arms}
    for t,values in table(2,n):
        stats['steps']+=len(arms)
        assert stats['steps']<=12000000
        for c,indices in arms.items():
            z=sum(values[i] for i in indices)
            if z>best[c]:
                best[c]=z
    return Fraction(max(best[reps[c]]+best[reps[1023^c]] for c in reps),16*comb(n,6))


if __name__=='__main__':
    reps=partitions()
    print('orbits',len(set(reps.values())))
    for n in (6,14,24,40,60):
        upper=separate(n,reps)
        print('split 2',n,upper,float(upper),upper<target)
        if n<=14:
            assert upper==joint(2,n)
        if n==14:
            assert upper==Fraction(6659,8008)
        if upper<target:
            break
    for a in (0,3,4,5,6,7,8):
        n=14
        upper=joint(a,n)
        print('split',a,n,upper,float(upper),upper<target)
    print(dict(stats))
