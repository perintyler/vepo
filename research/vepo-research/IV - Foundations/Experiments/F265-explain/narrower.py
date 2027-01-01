from math import comb,factorial,e
from itertools import combinations,permutations
from functools import cache
trees=sum((1<<n)*sum(comb(2*l-2,l-1)//l*comb(n+l-2,2*l-2) for l in range(1,n+1)) for n in range(1,7))
sorts=sum(factorial(n)+(1+n*n)*(3**comb(n,2) if n<5 else n*n+1) for n in range(2,9))
cuts=sum((n-1)*4**n for n in range(2,7))
limit=trees+sorts+cuts
assert limit<=460000
print('reserve',trees,sorts,cuts,limit)
count=0
def tick(num=1):
    global count
    assert count+num<=cuts
    count+=num
for n in range(2,7):
    def answers(w,S):
        return {(x,y) for i,x in enumerate(w) if x not in S for y in w[i+1:]
                if y in S and (x-y)%2 and w.index(y)-i<=3} or {None}
    hits=[]
    for i in range(1,n):
        j=2*i-2
        w=list(range(2*n))
        v=w.copy();v[j],v[j+2]=w[j+2],w[j]
        hit=0
        for mask in range(1<<(2*n)):
            tick()
            S={a for a in w if mask>>a&1}
            if answers(w,S).isdisjoint(answers(v,S)):
                hit+=1
                assert set(w[:max(0,j-1)])<=S<=set(w[:j+4])
        hits.append(hit)
    print('separators',n,hits)
print('total',count)
