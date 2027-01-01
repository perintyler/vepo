from search249 import *
from random import Random
rng=Random(249)
w=Work()
tested=cases=0
for it in range(141):
    n=rng.randint(2,4)
    k=rng.randint(2,3)
    B=[((i,1<<a),(j,1<<b))for i,j in combinations(range(n),2)for a,b in product(range(k),repeat=2)if not rng.randrange(4)]
    if not it:
        k,n=3,4
        B=[((i,1),((i+1)%4,2))for i in range(4)]+[((0,1),(2,1))]
    S,A=make([list(range(k))]*n,B)
    good=[x for x in product(range(k),repeat=n)if not violation(x,B)]
    if len(good)<2:continue
    g=Graph(S,A,True,None,w)
    w['compiled']=sum(len(ch)for i,ch in g.nodes)
    seed=size(route(*good[:2],A)),*good[:2]
    val,x,y=maximize(g,S,S,seed,w)
    assert x in good and y in good
    assert val==size(route(x,y,A))==max(size(route(a,b,A))for a,b in combinations(good,2))
    if not it:print('ring',val,w)
    cases+=1
    tested+=len(good)*(len(good)-1)//2
print(cases,tested,w)
