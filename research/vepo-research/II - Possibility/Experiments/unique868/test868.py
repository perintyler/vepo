from unique868 import *
from itertools import product
from random import Random
rng=Random(868)
w=Budget()
assert certify({1,2},[],{0:(1,)},set(),{0},w)[1] is None
# Single-bit transitions require a detour that turns the shared label off.
H=[(-1,-2,3),(-1,2,-3)]
obs={1:(1,),2:(2,)}
z,(a,b)=certify({1,2,3},H,obs,{1},{1,2},w)
assert not z['dormant'] and z['bound']==2
assert all(not valid(toggle(a,[i]),H) for i in (2,3))
for i in [1,2,3,1]:
    a=toggle(a,[i])
    assert valid(a,H)
assert a==b
# A dormant label can regress even on a Hamming geodesic.
obs={1:(1,),2:(2,),3:(1,-2)}
z,(a,b)=certify({1,2},[],obs,set(),{1,2},w)
assert z['dormant']==[3] and 3 in labels(toggle(a,[1]),obs)
V={1,2,3,4}
allx=[dict(zip(sorted(V),t)) for t in product([False,True],repeat=4)]
def candidate():
    return tuple(i*rng.choice([-1,1]) for i in rng.sample(sorted(V),rng.randint(1,3)))
def dist(x,y):return sum(x[i]!=y[i] for i in V)
n=m=count=0
for _ in range(500):
    H=[candidate() for _ in range(4)]
    models=[x for x in allx if valid(x,H)]
    if not models:continue
    obs={j:candidate() for j in range(6)}
    left,right=[labels(rng.choice(models),obs) for _ in range(2)]
    z,pair=certify(V,H,obs,left,right,w)
    pairs=[(x,y) for x in models if labels(x,obs)==left for y in models if labels(y,obs)==right]
    d=min(dist(x,y) for x,y in pairs)
    assert z['bound']<=d
    if pair is not None:
        n+=1
        assert [p for p in pairs if dist(*p)==d]==[pair] and d==z['bound']
    if z.get('conflict'):assert d>z['bound']
    if not z['dormant']:
        for x,y in pairs:
            if dist(x,y)!=d:continue
            m+=1
            for q in models:
                if dist(x,q)+dist(q,y)==d:
                    mid=labels(q,obs)
                    assert left&right<=mid<=left|right
                    for r in models:
                        if dist(x,q)+dist(q,r)+dist(r,y)==d:
                            assert (left^mid)<=(left^labels(r,obs))
                            count+=1
print(n,m,count,w)
