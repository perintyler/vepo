from collections import Counter
from math import log2,ceil
import sys
print(sys.version)
stats=Counter()
def tick(key='turns'):
    assert stats[key] < 2200000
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
def multirun(p,S,b,r,g,Q,alg):
    m=g*((1<<b)-1)*r
    assert S<=m<=p
    labels=set()
    total=Counter()
    for lost in range(1<<p):
        found=done=0
        def submit(L,stage):
            nonlocal found,done
            tick()
            assert L and not L&(found|done)
            labels.add((stage,L))
            total['calls']+=1
            total['pos']+=L.bit_count()
            bad=lost&L
            if bad:
                x=bad&-bad
                found|=x
                total['failed']+=1
                return x.bit_length()
            done|=L
            return 0
        def retry(L,group):
            while L:
                e=submit(L,(group,-L.bit_count()))
                if not e:return
                L^=1<<(e-1)
        if alg in ('cover','fixed'):
            i=0
            while True:
                D=(mask(0,min(i,S))&~found if i<m or alg=='fixed' else reduce(mask(0,m)&~found,b,r,g))
                L=D|mask(i,min(p,max(i+Q,S)))
                if not L:break
                i=submit(L,(0,i))
                if not i:break
            retry(mask(0,p)&~(done|found),1)
        elif alg=='block':
            retry(mask(0,p//2),0)
            retry(mask(p//2,p),1)
        else:retry(mask(0,p),0)
        assert done|found==mask(0,p) and found==lost and done&found==0
    assert total['failed']==p*(1<<(p-1))
    assert len(labels)<80000
    return total['pos']/2**p,len(set(L for _,L in labels)),len(labels),total['calls']
for b,r in [(2,1),(2,2),(2,3),(2,4),(3,1),(3,2),(4,1)]:
    n=((1<<b)-1)*r
    centers=set()
    for x in range(1<<n):
        tick('code')
        y=carve(x,b,r)
        assert y&x==y and y.bit_count()<=1
        c=x^y
        assert carve(c,b,r)==0
        centers.add(c)
    assert len(centers)==(1<<(n-b))+((1<<b)-1)*(1<<(n-b-r))
    print('centers',b,r,n,len(centers),n-log2(len(centers)))
for p,b,r,g,S in ((14,3,2,1,5),(14,2,2,1,3)):
    for name in ('block','retry'):
        print(p,name,multirun(p,S,b,r,g,3,name))
    for Q in (2,4,6):
        if b==2:print(p,'fixed',S,Q,multirun(p,S,b,r,g,Q,'fixed'))
        print(p,'code',b,r,g,S,Q,multirun(p,S,b,r,g,Q,'cover'))
print(stats)
