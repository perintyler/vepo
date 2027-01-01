from itertools import combinations, permutations, product
from math import prod, comb
from fractions import Fraction as Q
used=0
def reserve(c):
    global used
    assert used+c<=1600000
    used+=c

def onset(edges,x,order):
    last=len(order)+1
    first=last
    end=0
    for e in edges:
        missing=0
        earliest=last
        for j,i in enumerate(order,1):
            if e>>i&1:
                earliest=min(earliest,j)
                if not x>>i&1: missing=j
        if missing: first=min(first,missing)
        else: end=max(end,earliest)
    return end or first

for n,E in [(3,list(range(1,8))),(4,[sum(1<<i for i in e) for e in combinations(range(4),2)])]:
    count=0
    for mask in range(1<<len(E)):
        edges=[e for i,e in enumerate(E) if mask>>i&1]
        y=[any(x&e==e for e in edges) for x in range(1<<n)]
        for order in permutations(range(n)):
            reserve((n+1)*(1<<n))
            for x in range(1<<n):
                turn=onset(edges,x,order)
                for t in range(n+1):
                    u=sum(1<<i for i in order[:t])
                    assert (y[x|u]!=y[x&~u])==(t>=turn)
                    count+=1
    print("onsets n",n,"panels",count)
def cdf(h,r,p):
    return sum(comb(h,j)*p**j*(1-p)**(h-j) for j in range(r+1))
def cutoff(h,eps,alpha):
    return max(j for j in range(-1,h+1) if cdf(h,j,eps)<=alpha)
for h in range(1,10):
    a=Q(1,20)
    eps=Q(49,100)
    r=cutoff(h,eps,a)
    fail=[0,0,0]
    reserve(2**h)
    for seq in product(range(2),repeat=h):
        miss=sum(seq)
        fail[0]+=miss<=r
        fail[1]+=min(miss,h-miss)<=r
        fail[2]+=min(miss,h-miss)<=cutoff(h,eps,a/2)
    if h==5:
        print("five rows",r,fail)
        assert fail==[1,2,0]
    assert max(fail[0],fail[2])<=a*2**h
for h in (20,50,100,500,1000):
    reserve(4*(h+1))
    a=Q(1,20)
    eps=Q(1,10)
    # Incremental exact binomial lower tail for the larger sizes
    for L in (1,8):
        t=0
        for i in range(h+1):
            t+=comb(h,i)*9**(h-i)
            if t*20*L>10**h:break
        print(h,L,i-1)
print("units",used)

