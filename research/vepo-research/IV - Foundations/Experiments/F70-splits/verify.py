from random import Random
from collections import Counter

def splits(x):
    a=(x-1)&x
    while a:
        if a<x^a: yield a,x^a
        a=(a-1)&x

def run(w,n,six=False):
    U=(1<<n)-1
    T={x:0 for x in w if x.bit_count()==1}
    for x in range(1,U+1):
        if x not in T:
            T[x]=min(T[a]+w[a]+T[b]+w[b] for a,b in splits(x))
    D=6 if six else T[U]
    if not six: lo={x:min(T[x],D) for x in T}
    else:
        assert T[U]==w[3]+3
        lo={x:x.bit_count() if x.bit_count()>=3 else 0 for x in T}
    assert lo[U]==D
    for x in w:
        for a,b in splits(x):
            assert lo[x]<=lo[a]+w[a]+lo[b]+w[b]
            assert lo[x]+w[x]>=lo[a]+lo[b]
    return T[U]

rng=Random(70)
for j in range(180):
    n=2+j%4
    U=(1<<n)-1
    w={x:rng.randrange(11) if 1<x.bit_count()<n else 0 for x in range(1,U+1)}
    run(w,n)
print("small widths 180")
for W in range(3,51):
    w={x:(0,W,1,1,1,0)[x.bit_count()-1] for x in range(1,64)}
    T=run(w,6,True)
print("tree",T,"signed",6)

def defect(x,y,t=1):
    assert not x&y
    return Counter({x|y:t,x:-t,y:-t})
def closure(sets):
    known={i for i in sets if i.bit_count()==1}
    while True:
        old=len(known)
        for x in sets:
            for a,b in splits(x):
                trio={x,a,b}
                if trio<=sets and len(trio-known)<=1: known.update(trio)
        if old==len(known):return known
def identity(terms):
    c=Counter()
    for row in terms:c.update(row)
    assert {x:v for x,v in c.items() if v and x.bit_count()>1}=={63:1}
    assert all(c[1<<i]==-1 for i in range(6))
    known=closure(set(c))
    assert 63 not in known
    print("sets",len(c),"closed",len(known),"terms",len(terms))
identity([defect(7,8),defect(15,16),defect(31,32),defect(56,1),
          defect(57,2),defect(59,4),defect(7,56,-1)])
# Triple windows 123 -> 234 -> 345 -> 456. 2345 + 16 = full.
# F_123 = F_234 + t1 - t0, F_456 = F_345 + t4 - t5.
# F_234 + F_345 = 2F_2345 - t2 - t3.
# Thus F_full = 2(F_full - t6 - t7) - t2 - t3 + t1 - t0 + t4 - t5 + t8.
identity([defect(7,8),defect(14,1,-1),defect(14,16),defect(28,2),
          defect(28,32,-1),defect(56,4),defect(30,33,2),defect(1,32,2),
          defect(7,56,-1)])
