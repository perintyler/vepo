from fractions import Fraction as Q
from itertools import combinations
from math import comb

v=[i for i in range(32) if not i.bit_count()%2]
adj=[sum(1<<j for j,b in enumerate(v) if (a^b).bit_count()==4) for a in v]
assert len(v)==16 and all(a.bit_count()==5 for a in adj)
states=2**len(v)
charge=states*2
assert charge<=140000
es=[0]*states
reps={}
for mask in range(states):
    if mask:
        i=mask.bit_length()-1
        rest=mask^(1<<i)
        es[mask]=es[rest]+(rest&adj[i]).bit_count()
    reps.setdefault((mask.bit_count(),es[mask]),mask)
assert max(s for s,e in reps if not e)==5
assert max(e for s,e in reps if s==3)==2
print(len(reps))
full=(16,40)
other=[x for x in reps if x!=full]
charge+=2*comb(len(other),2)
assert charge<200000
def det(x,y):
    return x[0]*y[1]-x[1]*y[0]
def sub(x,y):
    return (x[0]-y[0],x[1]-y[1])
best=(0,)
for a,b in combinations(other,2):
    A,B,T=sub(a,full),sub(b,full),sub((8,10),full)
    d=det(A,B)
    if d==0:
        continue
    u,w=Q(det(T,B),d),Q(det(A,T),d)
    if min(u,w,1-u-w)>=0:
        best=max(best,(1-u-w,a,b,u,w))
print(best)
h,a,b,u,w=best
print(reps[a],reps[b])
print([min(e for s,e in reps if s==c) for c in range(17)])
print('charged',charge)
