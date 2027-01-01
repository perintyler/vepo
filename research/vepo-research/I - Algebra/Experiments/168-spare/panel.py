from itertools import product
from git_replay import TIP,git,changes
from collections import Counter
from spare import *
from test_tiers import instance
from locality import solve
commits=git('rev-list','--reverse','--first-parent',TIP).decode().splitlines()
base=Counter();seen={}
for j,c in enumerate(commits):
    for p,_,_ in changes(j and commits[j-1],c):
        if p in seen:base[seen[p]%4,j%4]+=1
        seen[p]=j
x=base+Counter({(u,v):2 for u in range(4) for v in range(4) if u!=v})
y=base+Counter({(0,0):19})
assert witness(4,3,x,y,False) is None
r,e=witness(4,3,x,y)
assert r==5
for size,extra in [(4,{}),(5,e)]:
    answers=[]
    for z in [x,y]:
        edges=z+Counter(extra)
        val=min(cost(edges,h,3) for h in product(range(4),repeat=size) if min(h)==0 and max(h)==3)
        answers.append(val)
        print(TIP,size,len(extra),sum(z.values()),val,flush=True)
    assert (answers[0]==answers[1])==(size==4)
# The common historical terms cancel at a pinned assignment. Exercise
# complete scripts on the two residual bundles with their smaller pins.
x=x-base;y=y-base
r,e=witness(4,3,x,y)
for size,extra in [(4,{}),(5,e)]:
    for z in [x,y]:
        edges=list((z+Counter(extra)).elements())+[(i,i) for i in range(size)]*2
        w=solve(instance(size,edges),13)
        assert w.exact
        print('program',size,len(z),w.lower,flush=True)
