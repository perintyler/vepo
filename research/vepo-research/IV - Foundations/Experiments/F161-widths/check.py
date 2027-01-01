from functools import cache
from itertools import product
from math import inf
units=0
def tick(n):
    global units
    units+=n
    assert units<530000
def schedule(s,R):
    @cache
    def best(l,r,q):
        if l==r:return 0,()
        if q==0:return inf,()
        ans=(inf,())
        low=inf
        for j in range(l,r):
            tick(1)
            low=min(low,s[j])
            a,b=best(l,j,q-1)
            c,d=best(j+1,r,q)
            ans=min(ans,(a+low+c,b+(q,)+d))
        return ans
    return best(0,len(s),R)
def score(s,v):
    stack=[]
    cost=0
    for i,x in enumerate(v):
        tick(1)
        while stack and v[stack[-1]]<x:stack.pop()
        l=stack[-1]+1 if stack else 0
        cost+=min(s[l:i+1])
        stack.append(i)
    return cost
for n in range(2,6):
    for tail in product((2,5),repeat=n-1):
        s=(1,)+tail
        for R in range(1,min(n,4)+1):
            price,plan=schedule(s,R)
            assert score(s,plan)==price==min(score(s,v) for v in product(range(1,R+1),repeat=n))
print('brute agreement')
for s in [(1,2,100,2,100),(1,100,2,100,2),(1,2,3,4,5,6),(1,6,5,4,3,2),(1,2,3,4,3,2)]:
    print(s,[schedule(s,R) for R in [1,2,3,4]])
print('units',units)
