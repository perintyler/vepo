from graph574 import *
from random import Random
from itertools import product
rng=Random(574)
w=Work()
tested=0
for _ in range(300):
    V=set(range(1,rng.randint(2,9)))
    assignment={i:rng.choice([False,True]) for i in V}
    R=[]
    for j in range(30):
        if len(V)<2:break
        a,b=[i*rng.choice([1,-1]) for i in rng.sample(sorted(V),2)]
        if satisfies((a,b),assignment):R.append((a,b))
    sig,forced=simplify(V,R,w)
    for vals in product((False,True),repeat=len(V)):
        x=dict(zip(V,vals))
        if all(satisfies(row,x) for row in R):
            assert all(x[i]==(x[abs(sig[i])]==(sig[i]>0)) for i in V)
            assert all(x[abs(i)]==(i>0) for i in forced)
            tested+=1
    G=graph(V,R,[],100)
    pins=set(rng.sample(sorted(V),rng.randrange(len(V)+1)))
    K={i:G[i]&pins for i in pins}
    for _,S in neighbors(G,pins):
        for i in S:K[i].update(S-{i})
    for rule in ['fill','degree']:
        assert min_fill(G,w,pins,rule)[2]==K
print(tested,dict(w))
G={0:set(range(1,51))}|{i:{0} for i in range(1,51)}
assert max(min_fill(G,Work())[1])==1 and min_fill(G,Work(),set(range(1,51)))[1]==[50]
