from pool507 import *
from spelling_cost import subsets
rng=random.Random(507)
for _ in range(400):
    n=rng.randrange(1,9)
    rows=[[rng.randrange(7) for i in range(n)] for j in range(rng.randrange(1,10))]
    curve,greedy,size=solve(rows,Work())
    for k in range(n+1):
        target=max(score(rows,s) for s in subsets((1<<n)-1) if s.bit_count()<=k)
        a,m=curve[min(k,len(curve)-1)]
        assert a==target==score(rows,m) and m.bit_count()<=k
curve,greedy,_=solve([[6,5,0],[6,5,0],[0,5,10]],Work())
assert curve[2][0]==22>greedy[2][0]==20
print('400 exhaustive matrices, greedy nonnesting witness')
