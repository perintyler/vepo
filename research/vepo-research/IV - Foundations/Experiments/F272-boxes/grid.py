from itertools import product,combinations
from math import isqrt,comb
import random
rng=random.Random(272)
count=0
def tick():
    global count
    assert count<400000
    count+=1
def vectors(n,m,h):
    if m==2:
        for x in product(range(0,n+1,h),repeat=m):yield x
        return
    for i in range(3):
        for s,t in [(h*h,1)]+[(r*h,max(1,isqrt(h**4//r**3))) for r in [1<<j for j in range(h.bit_length())]]:
            yield from product(*(range(0,n+1,t if j==i else s) for j in range(m)))
def choices(m,n):
    def rec(word,r):
        if not any(r):
            yield word
            return
        for j,k in enumerate(r):
            if k:
                z=list(r);z[j]-=1
                yield from rec(word+((j,n-k),),z)
    return rec((),[n]*m)
def trials(m,n,w,h):
    true=tuple((j,i) for i in range(n) for j in range(m))
    sets=sorted(set(vectors(n,m,h)))
    def valid(word):return all(len({i for i,_ in word[k:k+w]})==m for k in range(n*m-w+1))
    def answer(word,q):
        return {(x,y) for i,x in enumerate(word) if x[1]>=q[x[0]]
                for y in word[i+1:i+1+w] if y[1]<q[y[0]]} or {None}
    test=[answer(true,q) for q in sets]
    viable=set();j=0
    for v in choices(m,n):
        tick()
        if not valid(v):continue
        for x,q in zip(test,sets):
            tick()
            if x.isdisjoint(answer(v,q)):break
        else:
            j+=1
            b=[0]*m;viable.add(tuple(b))
            for x,_ in v:b[x]+=1;viable.add(tuple(b))
    print('layouts',m,n,w,h,len(sets),j,len(viable))
total=0
cases=[(2,4,3,h) for h in (1,2,3)]+[(3,3,5,h) for h in (1,2)]
for m,n,w,h in cases:
    total+=(1+len(set(vectors(n,m,h))))*(comb(n*m,n)*(comb(2*n,n) if m==3 else 1))
print('reserve',total+10000)
assert total+10000<=400000
for args in cases:trials(*args)
for _ in range(10000):
    tick()
    w=rng.choice([3,4,5,8])
    # A failed short edge at true ranks u<v, true cutoffs separated by g.
    # If y was added above its proposed cutoff, x is too far into the future.
    g=rng.randrange(100*w*w,10000*w*w)
    d=g//(16*w*w)
    shift=rng.randint(1,d)
    u=g+shift-rng.randint(1,w)
    assert u//w>w*(shift+1)
    # reflected case: x omitted below its proposed cutoff
    v=-shift+rng.randint(1,w)
    assert (g-v)//w>w*(shift+1)
print('total',count)
