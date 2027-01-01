from itertools import product, combinations
from fractions import Fraction as Q
used=0
def reserve(n):
    global used
    assert used+n<=180000
    used+=n

# Full labelled opening masks and adaptive triples of names at n=4.
masks=list(map(set,combinations(range(4),2)))
def flags(B):
    return ((0 in B)!=(1 in B),(0 in B)!=(2 in B))
for k in range(1,7):
    reserve(len(masks)**k)
    ring=line=0
    for rows in product(masks,repeat=k):
        f=list(map(flags,rows))
        tail=all(f[i][0 if f[i-1][0] else 1] for i in range(1,k))
        line+=tail and f[0][0]
        ring+=tail and f[0][0 if f[-1][0] else 1]
    assert line==4**k and ring==4**k+2**k
    print('n=4',k,line,ring)

# Both orientations check full labelled pair splits, triple hit counts by expansion.
def twist(a):
    return (-1)**((a&(a>>1)&21).bit_count()%2)
def sign(a,i):
    return twist(a)*(-1)**((a&i).bit_count()%2)

n=64
reserve(n*n+2*63+2*41664+3*64)
T=[sum(sign(a,i) for a in range(64)) for i in range(n)]
assert set(T)=={8,-8}
for s in (-1,1):
    peak=max((3*n+s*(T[i]+T[j]+T[k]-3*T[i^j^k]))//8
             for i,j,k in combinations(range(n),3))
    cuts=[{i for i in range(n) if s*sign(a,i)<0} for a in range(1,n)]
    assert peak<=32 and all(len(B)==32 for B in cuts)
    assert sorted([list(map(flags,cuts)).count(pair) for pair in product((False,True),repeat=2)])==[15,16,16,16]
    assert [sum(1-2*(i in B) for B in cuts) for i in range(n)]==[s*(x-1) for x in T]
    print('orientation',s,'triple peak',peak)
for beta in (Q(0),Q(1,7),Q(1,3),Q(2,3),Q(1)):
    reserve(3*n)
    heavy=1/(1+beta)
    rare=1-heavy
    assert heavy*beta==rare
    strength=(heavy*beta**2+rare)*sum((x-1)**2 for x in T)/(n*63)
    assert strength==beta
    assert min(rare,heavy*(1-beta)/2)==min(beta,(1-beta)/2)/(1+beta)
    print('alignment fraction',beta,'majority mass',heavy)
print('charged',used)
