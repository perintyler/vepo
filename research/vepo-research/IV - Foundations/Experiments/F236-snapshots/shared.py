from math import isqrt
from itertools import combinations_with_replacement
def shared(g):
    # A fresh root and one live cursor are free. Outer and inner saved positions.
    n=len(g)
    h=isqrt(n-1)+1
    work=inner=tests=0
    learned={}
    upper=0
    outer=-1
    def learn(i,lo,hi):
        nonlocal work,inner,tests
        if lo==hi:
            learned[i]=lo
            return lo
        assert 1<=i<=upper and upper-i<=2*h and outer==n+1-upper
        work+=upper-i+1
        # Extend the base to F^(D-i) S. Scan F forward, checkpoint before S.
        j=lo
        work+=j
        inner+=j
        while True:
            tests+=1
            work+=1
            if g[i-1]<=j or j+1>=hi:break
            j+=1
            work+=1
            inner+=1
        learned[i]=j if g[i-1]<=j else hi
        return learned[i]
    previous=1
    for batch in range(0,(n+1)//2,h):
        upper=min(n,2*(batch+h))
        outer=n+1-upper
        work+=outer
        for t in range(batch,min((n+1)//2,batch+h)):
            i=2*(t+1)
            current=learn(i,previous,n+1) if i<=n else n+1
            learn(i-1,previous,current)
            previous=current
    assert tuple(learned[i+1] for i in range(n))==g
    assert tests<=4*n and inner<=3*n*n/4+6*n
    assert work<=3*n*n/4+16*n*h
    return work,inner,tests
def waves(g,last):
    n=len(g)
    h=isqrt(n-1)+1
    known={0:1,n+1:n+1}
    cost=n
    for r in range(last):
        new={}
        for i in range(1,n+1):
            if i in known:continue
            if r==0 and last>1 and i%(2*h):continue
            if r==1 and last==3 and i%2:continue
            lo=known[max(j for j in known if j<i)]
            hi=known[min(j for j in known if j>i)]
            # Fixed batch queries all j from lo to hi-1. Account startup and S probes.
            if hi>lo:cost+=hi+hi-lo
            new[i]=lo+sum(g[i-1]>j for j in range(lo,hi))
        known.update(new)
    assert tuple(known[i+1] for i in range(n))==g
    assert cost<={1:2*n*n+2*n,2:n*n+18*n*h,3:.75*n*n+20*n*h}[last]
    return cost
if __name__=='__main__':
    ops=0
    for n in range(1,10):
        peak=[0]*6
        for g in combinations_with_replacement(range(1,n+2),n):
            assert ops+4<=410000
            ops+=4
            costs=(*shared(g),*(waves(g,j) for j in (1,2,3)))
            peak=list(map(max,zip(peak,costs)))
        print(n,peak,ops)
