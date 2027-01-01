from itertools import product
from repair_rules import labels
V=range(1,5)
points=list(product([False,True],repeat=4))
def x(a):return dict(zip(V,a))
terms=[tuple(i*v for i,v in zip(V,values) if v) for values in product([-1,0,1],repeat=4)]
obs=dict(enumerate(terms))
active={a:labels(x(a),obs) for a in points}
def d(a,b):return sum(p!=q for p,q in zip(a,b))
n=count=0
for a,b in product(points,repeat=2):
    cover=active[a]|active[b]
    for c,e in product(points,repeat=2):
        if d(a,c)+d(c,e)+d(e,b)==d(a,b):
            n+=1
            assert active[a]^ (active[c]&cover) <= active[a]^ (active[e]&cover) <=active[a]^active[b]
            count+=len(cover)
print(n,count)
