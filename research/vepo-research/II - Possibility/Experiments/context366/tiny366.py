from mask366 import *
from random import Random
from detour import valid
r=Random(366);stats=[0,0,0]
for j in range(150):
    V=list(range(1,3+j%6))
    R=[tuple(r.choice([-1,1])*v for v in r.sample(V,r.randint(1,len(V))))for _ in range(j%14)]
    H=[r.choice([-1,1])*v for v in r.sample(V,r.randint(1,len(V)))]
    good=[{v for v in V if i>>(v-1)&1}for i in range(1<<len(V))]
    truth={sum(1<<j for j,x in enumerate(H)if (abs(x)in S)!=(x>0))for S in good if valid(S,R)}
    possible=set(exclude(R,H,Work()))
    assert truth<=possible
    if len(H)==len(V):assert truth==possible
    for i,x in enumerate([1<<len(H),len(possible),len(truth)]):stats[i]+=x
print(150,stats)
