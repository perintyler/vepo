from collections import Counter
def flips(k,r):
    if not r:return
    p=min(k,(k*k-1).bit_length())
    d=k-p
    B=min(r,1<<p)
    L=min((1<<d)-1,r//((B+d-1)//d)) if d else 0
    for b in range(B):
        if b:yield d+(b&-b).bit_length()-1
        if r<B+1:
            yield from range(d)
            continue
        for i in range(1,L+1):
            yield (b+(i&-i).bit_length()-1)%d
def assess(k,r):
    used=Counter()
    seen={0}
    s=0
    for i in flips(k,r):
        assert 0<=i<k
        used[i]+=1
        s^=1<<i
        assert s not in seen
        seen.add(s)
    n=len(seen)
    assert not used or max(used.values())<=r
    u=min(1<<k,k*r+(r%2))
    assert n<=u
    return n,u
cases=[(k,r) for k in range(1,14) for r in sorted({1,2,3,k,k*k-1,k*k,k*k+1,(1<<k)//k,1<<k}) if r]
units=sum(2*(1<<k) for k,r in cases)+30000
assert units<=340000 and 2*units+620000<=1500000
for k,r in cases:
    n,u=assess(k,r)
    print(k,r,n,u)
for k in (32,64,128,256,1024):
    p=(k*k-1).bit_length()
    d=k-p
    B=1<<p
    for r in (1,5,k,k*k-1,k*k,B-1,B,2**k//k,2**k):
        b=min(r,B)
        t=(b+d-1)//d
        count=b*(d+1) if r<=B else b*min(1<<d,r//t+1)
        u=min(1<<k,k*r+1)
        assert count<=u and count*k>=(k-p-2)*u
    print("uniform lower fraction",k,k-p-2,k)
print("units",units)
