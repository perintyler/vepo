from triangular import price, signature
from itertools import product,permutations,combinations
from progress import _bits
from consider import generators,insert

def unique(rows,cols):
    for k in reversed(range(1,min(len(rows),len(cols))+1)):
        for js in combinations(rows,k):
            for ii in combinations(cols,k):
                if sum(all(rows[j]>>i&1 for j,i in zip(js,x)) for x in permutations(ii))==1:return k
    return 0
cases=orders=moves=differences=0
def test(d,a):
    global cases,orders,moves,differences
    z=price(d,a)
    rows={j:c&a for j,c in enumerate(d) if not a>>j&1}
    edges=generators(d)
    raw={j:sum(1<<i for i,k in edges if k==j and a>>i&1) for j in rows}
    assert unique(rows,list(_bits(a)))==z.worst
    differences+=unique(raw,list(_bits(a)))!=z.worst
    observed=set()
    worst=-1
    for seq in permutations(_bits(a)):
        if any(seq.index(i)>seq.index(j) for j in seq for i in _bits(d[j])):continue
        orders+=1
        cur=0
        sigs={signature(rows,0)}
        for i in seq:
            cur|=1<<i
            sigs.add(signature(rows,cur))
            moves+=1
        if seq==z.producer:assert len(sigs)==z.worst+1
        observed.update(sigs)
        worst=max(worst,len(sigs)-1)
    assert worst==z.worst and len(observed)==z.labels
    seen=0
    for i,j in z.matching:
        assert rows[j]>>i&1 and not seen>>i&1
        seen|=rows[j]
    cases+=1
    assert moves<1000000
for n,m in product(range(1,4),repeat=2):
    for rows in product(range(1<<n),repeat=m):
        test(tuple(1<<i for i in range(n))+tuple(x|1<<(n+j) for j,x in enumerate(rows)),(1<<n)-1)
print(cases,orders,moves,differences)
for n in range(1,6):
    for d in product(*(range(1<<i,2<<i) for i in range(n))):
        if any(d[i]&~mask for mask in d for i in _bits(mask)):continue
        for a in range(1<<n):
            if not any(d[i]&~a for i in _bits(a)):test(d,a)
    print(n,cases,orders,moves,differences)
d=insert(tuple(1<<i for i in range(6)),[(0,2),(5,4),(0,3),(1,4),(2,5),(1,3)])
test(d,7)
print("counter",d,price(d,7).worst,differences)
for k in range(1,6):
    n=2**k
    r=2*k
    s=n+r
    full=(1<<s)-1
    edges=[(i,i+s) for i in range(s)]
    for i in range(n):
        for j in range(k):
            b=i>>j&1
            edges.extend([(i,n+2*j+b),(s+n+2*j+1-b,s+i)])
    d=insert(tuple(1<<i for i in range(2*s)),edges)
    assert set((i,j) for i,j in generators(d) if i<s<=j)=={(i,i+s) for i in range(s)}
    p=price(d,full,300000)
    assert p.worst==r+1
    print("bits",k,s,p.labels,p.worst,p.moves)
for n in (2,4,16,64,128):
    base=(1<<n)-1
    d=tuple(1<<i for i in range(n))+tuple((base^(1<<i))|(1<<(n+i)) for i in range(n))+tuple(base|(1<<(n+i))|(1<<(2*n+i)) for i in range(n))
    edges=generators(d)
    assert {(i,j) for i,j in edges if i<n and j>=2*n}=={(i,2*n+i) for i in range(n)}
    p=price(d,base,300000)
    assert p.worst==2 and p.labels==n+2
    print("dense",n,p.worst,p.labels,p.moves)
