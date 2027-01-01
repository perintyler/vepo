from itertools import combinations,product
from collections import Counter
from math import log,log2,prod
from fractions import Fraction as F
from random import Random
units=0
def charge(n):
    global units
    assert units+n<=750000
    units+=n

edges=list(combinations(range(4),2))
classes=Counter()
for values in product(range(5),repeat=6):
    charge(6)
    sums=[0]*4
    code=[]
    for (u,v),a in zip(edges,values):
        if not a:
            code.append(-1)
            continue
        b,c=divmod(a-1,2)
        sums[u]+=b
        sums[v]+=c
        code.append(b^c)
    classes[tuple(sums),tuple(code)]+=1
stats=Counter((6-code.count(-1),v) for (_,code),v in classes.items())
for c in (1,2,3):
    hist=Counter()
    for (e,v),num in stats.items():
        charge(1)
        hist[v]+=num*v*F(c,16)**e*F(4-c,4)**(6-e)
    assert sum(hist.values())==1
    print('exact n=4',c,'unique',hist[1],'success',sum(p/v for v,p in hist.items()),
          'bits',round(sum(float(p)*log2(v) for v,p in hist.items()),6))

def sample(n,c,rng):
    adj=[[] for _ in range(n)]
    charge(n*(n-1)//2)
    for x,y in combinations(range(n),2):
        if rng.randrange(n)<c:
            a,b=rng.randrange(2),rng.randrange(2)
            adj[x].append((y,a,b))
            adj[y].append((x,b,a))
    cycles=0
    def visit(path,first,last):
        nonlocal cycles
        charge(len(adj[path[-1]])+1)
        for y,a,b in adj[path[-1]]:
            if a==last: continue
            if y==path[0] and len(path)>=3 and first!=b:
                cycles+=1
            elif len(path)<5 and y>path[0] and y not in path:
                visit(path+(y,),a if first is None else first,b)
    for x in range(n): visit((x,),None,None)
    assert cycles%2==0
    return cycles//2

rng=Random(450)
n=32
for c in (1,2,3):
    trials=50
    hist=Counter(sample(n,c,rng) for _ in range(trials))
    expected=sum(prod(range(n-j+1,n+1))*(c/(2*n))**j/(2*j) for j in (3,4,5))
    print('short n=32',c,sorted(hist.items()),round(expected,6))
print('charged incl replay',2*units)
