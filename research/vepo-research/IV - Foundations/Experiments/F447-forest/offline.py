from itertools import product
from math import comb
from collections import Counter
units=0
def charge(n):
    global units
    assert units+n<=750000
    units+=n

def forest(k):
    return (tuple((i,j) for i,j in enumerate(seq) if i!=j)
            for seq in product(*(range(i+1) for i in range(k))))
def deg(k,E):
    return max(Counter(v for e in E for v in e).values(),default=0)
def paths(sizes):
    n=0
    E=[]
    for r in sizes:
        E.extend((i,i+1) for i in range(n,n+r-1))
        n+=r
    return tuple(E)

def poly(k,d,E):
    charge((1<<len(E))+k+1)
    matching=Counter()
    for take in product((0,1),repeat=len(E)):
        if len({v for e,t in zip(E,take) if t for v in e})==2*sum(take):
            matching[sum(take)]+=1
    return [sum((-1)**t*a*comb(k-2*t,j-2*t)*d**(j-2*t)
                for t,a in matching.items() if j>=2*t) for j in range(k+1)]

def actual(k,d,E):
    used=[0]*k
    conflict=[]
    for i,j in E:
        used[i]+=1
        used[j]+=1
        conflict.append((i,j,used[i],used[j]))
    charge((d+1)**k)
    counts=[0]*(k+1)
    for slots in product(range(d+1),repeat=k):
        if any(slots[i]==a and slots[j]==b for i,j,a,b in conflict): continue
        counts[k-slots.count(0)]+=1
    return counts

for k in range(2,8):
    cases=0
    for e in range(k):
        t=k-e
        a,r=divmod(k,t)
        balanced=paths([a+1]*r+[a]*(t-r))
        for d in {2,max(2,e)}:
            high=poly(k,d,balanced)
            low=poly(k,d,[(0,i) for i in range(1,e+1)]) if d>=e else [0]*(k+1)
            for E in forest(k):
                if len(E)!=e or deg(k,E)>d: continue
                values=poly(k,d,E)
                assert all(x<=y<=z for x,y,z in zip(low,values,high))
                cases+=1
    print(k,cases,units)
for k,d,E in [(6,2,paths([3,3])),(6,2,paths([2,4])),(5,4,paths([5])),(5,4,[(0,i) for i in range(1,5)])]:
    vector=actual(k,d,E)
    assert vector==poly(k,d,E)
    print(k,d,E,vector)
print('charged incl replay',2*units)
