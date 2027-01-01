from itertools import combinations,product
from collections import Counter
from math import comb
import random
def merge(word,a,b):
    return tuple(int(x==b) for x in word if x==a or x==b)
def states(w):
    mask=0
    yield mask
    for x in w:
        mask^=1<<x
        yield mask
def common(w):
    return len({merge(w,a,b) for a,b in combinations(range(3),2)})==1
for k in (2,4):
    counts=Counter()
    for a in combinations(range(3*k),k):
        remaining=set(range(3*k))-set(a)
        for b in combinations(sorted(remaining),k):
            w=tuple(0 if i in a else 1 if i in b else 2 for i in range(3*k))
            counts['all']+=1
            if common(w):
                counts['same']+=1
                assert not {2,5}<=set(states(w)),w
    print('triple',k,counts)
# Given identical two-letter projections across a 2x2 rectangle,
# each global cut must yield four lattice points on one monotone path.
count=0
for r in range(1,8):
    for ix in combinations(range(2*r),r):
        i=j=0
        points={(0,0)}
        for t in range(2*r):
            i+=int(t in ix)
            j+=int(t not in ix)
            points.add((i,j))
        for a,b in combinations(points,2):
            assert a[0]==b[0] or a[1]==b[1] or (a[0],b[1]) not in points or (b[0],a[1]) not in points
        count+=1
print('rectangle paths',count)
def check(n,d,w):
    ms=list(states(w))
    assert ms[-1]==0
    distinct=set(ms)
    for S in combinations(range(n),d):
        sub=sum(1<<i for i in S)
        seen={mask&sub for mask in distinct}
        for k in range(3):
            assert all(sum(1<<i for i in T) in seen for T in combinations(S,k))
    return len(w),len(distinct)
for n in range(3,25):
    seq=list(range(n))
    w=seq*2
    assert check(n,2,w)[0]==2*n
    pulse=[v for v in seq for _ in range(2)]
    w=pulse+seq+pulse+seq
    assert check(n,3,w)[0]==6*n
    if n in (3,24):print('three',n,check(n,3,w))
rng=random.Random(110)
for n in (5,10,20,32):
    # Each pass through a permutation gives all its prefix cuts
    w=[]
    need={S:set(sum(1<<i for i in T) for k in (1,2) for T in combinations(S,k))
          for S in combinations(range(n),4)}
    while need:
        seq=list(range(n))
        rng.shuffle(seq)
        for S in list(need):
            x,y,*_=sorted(S,key=seq.index)
            need[S].discard(1<<x)
            need[S].discard((1<<x)|(1<<y))
            if not need[S]:del need[S]
        w.extend(seq*2)
        assert len(w)<=100000
    print('four',n,check(n,4,w),len(w)//(2*n))

