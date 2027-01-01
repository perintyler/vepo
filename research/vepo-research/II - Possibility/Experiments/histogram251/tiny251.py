from histogram251 import *
from random import Random
rng=Random(251)
w=Work()
total=cases=0
for it in range(120):
    n=rng.randint(2,4)
    k=rng.randint(2,3)
    B=[((i,1<<a),(j,1<<b))for i,j in combinations(range(n),2)for a,b in product(range(k),repeat=2)if not rng.randrange(4)]
    S,A=make([list(range(k))]*n,B)
    good=[x for x in product(range(k),repeat=n)if not violation(x,B)]
    if not good:continue
    g=Graph(S,A,True,None,w)
    got=histogram(g,S,S,w)
    assert got==Counter(max(1,size(route(x,y,A)))for x in good for y in good)
    cases+=1
    total+=len(good)**2
print(cases,total,w)
for n in (2,4,6):
    B=[((i,1<<a),(i+n,1<<(1-a)))for i in range(n)for a in range(2)]
    S,A=make([[0,1]]*(2*n),B)
    w=Work()
    print('matching',n,histogram(Graph(S,A,True,None,w),S,S,w),w)
n=30
B=[((i,2),(i+n,2))for i in range(n)]
S,A=make([[0,1]]*(2*n),B)
w=Work()
assert histogram(Graph(S,A,True,None,w),S,S,w)=={1:9**n}
print('disjoint',n,9**n,w)
