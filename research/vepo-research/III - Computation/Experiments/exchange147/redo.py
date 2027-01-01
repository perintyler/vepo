from functools import cache
from math import log2,ceil
@cache
def prices(p,s,B):
    c=[s/log2(p/s)]
    for j in range(B):
        x=c[-1]
        a=min(-2,x-2)
        b=min(x,log2(max(1,x)))
        for _ in range(42):
            m=(a+b)/2
            if m+2**m>x:b=m
            else:a=m
        c.append(b)
    return c
from collections import Counter
from math import log2,ceil
import sys
print(sys.version)
stats=Counter()
def tick(key='turns'):
    assert stats[key] < 2850000
    stats[key]+=1
def mask(a,b):
    return (1<<b)-(1<<a)
def carve(x,b,r):
    synd=0
    for j in range(1,1<<b):
        if (x&mask((j-1)*r,j*r)).bit_count()&1:synd^=j
    y=x&mask((synd-1)*r,synd*r) if synd else 0
    return y&-y
def reduce(H,b,r,g):
    n=((1<<b)-1)*r
    return sum(carve(H>>(n*i),b,r)<<(n*i) for i in range(g))
def indices(L):
    while L:
        v=L&-L
        yield v.bit_length()-1
        L^=v
def run(p,s,k,R,Q):
    S=s+2
    m=p+1
    B=k+R-2
    table=prices(p,s,B)
    assert S<=m
    allbits=mask(0,p)
    stages=set()
    agg=Counter()
    for bad in range(1<<p):
        done=found=known=success=repeats=pos=calls=0
        def submit(L,st,last=0):
            nonlocal done,found,known,success,repeats,pos,calls
            tick()
            assert L and not L&(found|done)
            size=L.bit_count()+bool(last)
            pos+=size
            calls+=1
            assert len(stages)<390000
            stages.add((st,L,last))
            x=bad&L
            if x:
                x&=-x
                found|=x
                known|=(x-1)&L
                return x.bit_length()
            known|=L
            if last:
                assert last&found==last
                repeats+=1
                return -1
            success+=1
            done|=L
            return 0
        def retry(L,group):
            while L:
                e=submit(L,(group,-L.bit_count()))
                if not e:break
                L^=1<<(e-1)
        if not B:
            i=0
        else:
            i=submit(mask(0,S),(0,0))
            if not i:
                retry(mask(S,p),5)
                i=p
            else:
                last=found
                left=B
                while i<p and left:
                    q=min(p-i,max(1,ceil(log2(p-i)+table[left])))
                    z=submit(mask(i,i+q),(2,i),last if repeats<R else 0)
                    if z<=0:
                        i+=q
                        left-=1
                    else:i=z
        if i==p:
            for a,c in [(0,p//2),(p//2,p)]:
                z=mask(a,c)&known&~done
                if z:submit(z,(3,a))
        else:
            assert success<=k-2
            while True:
                D=mask(0,min(i,S))&~(found|done)
                L=D|mask(i,min(p,max(i+Q,S)))
                if not L:break
                i=submit(L,(4,i))
                if not i:break
            retry(allbits&~(done|found),5)
        assert found==bad and done|found==allbits and done&found==0 and success<=k
        assert repeats<=R
        agg.update(pos=pos,repeats=repeats,calls=calls,excess=int(repeats>1))
    feasible=len(stages)<=2**(p-s)
    print('p s k R Q positions repeats excess appearances distinct calls feasible',p,s,k,R,Q,agg['pos']/2**p,agg['repeats']/2**p,agg['excess'],agg['calls'],len({(L,x) for st,L,x in stages}),len(stages),feasible,flush=True)

for p,s in [(10,2),(12,3)]:
    for B in range(7):
        for R in range(B+1):
            run(p,s,2+B-R,R,3)
print(stats)
