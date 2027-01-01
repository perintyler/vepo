from math import prod,sqrt,log,exp
from itertools import product
from collections import Counter
from fractions import Fraction
ops=0
def step(n):
    global ops
    assert ops+n<=265000
    ops+=n
M=9
panels=((0,1,2),(3,4,5),(6,7,8),(0,3,6))
p=3
def value(P,i,z):
    return 1 if i not in P else 1.5-(((P.index(i)+1)&z).bit_count()%2)
tuples=list(product(range(M),repeat=p))
pred={}
cost={}
step(len(tuples))
for tup in tuples:
    ms=[sum(prod(value(P,i,z) for i in tup) for z in range(4))/4 for P in panels]
    pred[tup]=prod(ms)
    cost[tup]=sum(abs(m-1) for m in ms)
    assert log(pred[tup])<=cost[tup]+1e-12
actual=Counter()
ratio=0
selections=set()
for hist in product(range(4),repeat=len(panels)):
    step(1+len(tuples))
    Z=[prod(value(P,i,z) for P,z in zip(panels,hist)) for i in range(M)]
    U=tuple(sorted(sorted(range(M),key=lambda i:-Z[i])[:4]))
    selections.add(U)
    mass=sum(Z[i] for i in U)
    w=[Z[i]/mass if i in U else 0 for i in range(M)]
    def bound(q):
        return p*.5*sqrt(max(w)*q)*(1+.5*q)**(p-1)
    lim=sum(bound(sum(w[i] for i in P)) for P in panels)
    moment=good=0
    for tup in tuples:
        actual[tup]+=prod(Z[i] for i in tup)
        weight=prod(w[i] for i in tup)
        moment+=weight*cost[tup]
        if cost[tup]<=2*lim:good+=weight
    assert moment<=lim and good>=.5
    ratio=max(ratio,moment/lim)
assert all(actual[tup]==4**len(panels)*pred[tup] for tup in tuples)
print('max joint moment',max(pred.values()),'distinct',max(pred[t] for t in tuples if len(set(t))==p))
print('menus',len(selections),'largest cost ratio',round(ratio,6),'ops',ops)
