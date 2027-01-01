from itertools import product,combinations
from random import Random
from math import comb
rng=Random(3802)
for b in (1,2,3):
    n=1<<b
    pads=[('0','0'*(1+(1<<i))) for i in range(b)]
    pattern=[('0','1')]*(n-1)+[('1',)]+[('0','1')]*(n-1)+[('1',)]
    menus=pads+pattern+pads
    L=2*b+3*n-1
    count=0
    if b<3:
        words=set()
        for p in product(*menus):
            count+=1
            w=''.join(p)
            assert w not in words
            words.add(w)
    for u in product('01',repeat=n):
        prefix='0'*(b+n-1)+''.join(u)
        for i in range(n):
            suffix='0'*i+'1'+'0'*(b+n-1-i)
            w=prefix+suffix
            assert len(w)==L
            seen={0}
            for site in menus:
                seen={x+len(y) for x in seen for y in site if w.startswith(y,x)}
            assert (L in seen)==(u[i]=='1')
    print('markers',n,count,(1<<n)*n)
total=0
for t in range(80):
    n=rng.randrange(2,13)
    k=rng.randrange(1,n+1)
    c=[i%k for i in range(n)]
    edge={(i,j) for i,j in combinations(range(n),2) if c[i]==c[j] or rng.randrange(4)==0}
    h=2*n
    s=[h*((2*n+1)*i*i+i) for i in range(n)]
    assert len({b-a for a,b in combinations(s,2)})==comb(n,2)
    R=s[-1]
    D=R+h
    assert D>=2*len(edge)
    # Symbolic evaluation after removal of the common power of 2.
    # No pattern or output is expanded.
    z=0
    counts=[0]*(n+1)
    for m in range(1,1<<n):
        total+=1
        if any(m>>i&1 and m>>j&1 for i,j in edge): continue
        span=s[m.bit_length()-1]-s[(m&-m).bit_length()-1]
        j=m.bit_count()
        assert j<=k
        counts[j]+=1
        z+=(-1)**(j+1)<<(D*(n-j)+R-span)
    answer=[0]*(n+1)
    mask=(1<<D)-1
    for j in range(n,0,-1):
        q=(z*(-1)**(j+1))&mask
        answer[j]=q%((1<<h)-1)
        z=(z-(-1)**(j+1)*q)>>D
    assert not z and answer==counts
print('symbolic',total)
