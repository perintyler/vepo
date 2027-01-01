from math import log,exp,ceil
from itertools import product
used=0
def charge(n=1):
    global used
    assert used+n<=145000
    used+=n
# Each row gives work in ticks and weights at 0,1,... ticks, total 8.
# idle, one path, length two, two checks on length two, pair under shared
# first step, two independent unit paths, length three
actions=[(0,(8,)),(2,(4,4)),(3,(6,0,2)),(4,(4,2,2)),
         (5,(5,0,3)),(4,(2,6)),(4,(7,0,0,1))]
def envelope(s):
    charge(30)
    g=[log(sum(x*exp(s*i) for i,x in enumerate(w))/8) for _,w in actions]
    return max([g[i] for i,(a,_) in enumerate(actions) if a<=3]+
               [(g[i]*(b-3)+g[j]*(3-a))/(b-a) for i,(a,_) in enumerate(actions)
                for j,(b,_) in enumerate(actions) if a<3<b])
def rate(t):
    lo,hi=0.,12.
    for _ in range(55):
        a=(2*lo+hi)/3
        b=(2*hi+lo)/3
        if t*a-envelope(a)<t*b-envelope(b):lo=a
        else:hi=b
    x=(lo+hi)/2
    return x*t-envelope(x)
I=rate(1.)
V=envelope(1e-7)/1e-7
print('speed and rate',V,I)
def static(m):
    # sorted multisets with total work <=3m
    best=0
    def go(start,left,budget,p):
        nonlocal best
        if left==0:
            best=max(best,sum(p[m:]))
            return
        for j in range(start,len(actions)):
            cost,w=actions[j]
            if cost>budget:continue
            charge(len(w)*len(p))
            q=[0]*(len(p)+len(w)-1)
            for a,x in enumerate(p):
                for b,y in enumerate(w):
                    q[a+b]+=x*y
            go(j,left-1,budget-cost,q)
    go(0,m,3*m,[1])
    return best
from functools import cache
@cache
def dynamic(n,c,t):
    if t<=0:return 8**n
    if n==0 or t>min(3*n,c):return 0
    best=0
    for cost,w in actions:
        if cost<=c:
            charge()
            best=max(best,sum(x*dynamic(n-1,c-cost,t-i) for i,x in enumerate(w) if x))
    return best
for n in (1,2,3,4,6,8,10,12):
    a=dynamic(n,3*n,n)
    r=log(8)-log(a)/n
    assert r+1e-10>=I
    if n<=4:
        f=static(n)
        assert f<=a
        print(n,'adaptive',a,'static',f,'denom',8**n)
    print('rate',n,r)
print('charged',used)
