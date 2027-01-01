from math import comb
def runs(bits):return (bits&~(bits<<1)).bit_count()
def restricted(S,a):
    j=0
    z=0
    while S:
        b=S&-S
        if b&a:z|=1<<j
        S^=b
        j+=1
    return z
def rank(rows):
    piv={}
    for x in rows:
        while x.bit_length() in piv:x^=piv[x.bit_length()]
        if x:piv[x.bit_length()]=x
    return len(piv)
units=3*sum(4**m for m in range(2,9))+260000
assert units<=750000
for m in range(2,9):
    for r in range(1,4):
        C=[x for x in range(1<<m) if runs(x)<=r]
        d=min(m,2*r)
        assert len(C)==sum(comb(m,i) for i in range(d+1))
        mat=[sum(1<<i for i,x in enumerate(C) if x&S==S)
             for S in range(1<<m) if S.bit_count()<=d]
        assert rank(mat)==len(C)
        for x in C:
            for S in range(1<<m):
                K=runs(restricted(S,x))
                assert sum((-1)**i*comb(K,i) for i in range(r+1))==(not S&x)
    print(m,"ok")
for k in (2,4,7):
    m=k+2**k-1
    C=[0]+[1<<i for i in range(m)]+[A|(1<<(k+A-1)) for A in range(1,2**k)]
    assert len({x&((1<<k)-1) for x in C})==1<<k
    for A in range(1,2**k):
        assert sum(bool(x&(A&-A) and x&(1<<(k+A-1))) for x in C)==1
    print(k,m,len(C))
print("units",units)
