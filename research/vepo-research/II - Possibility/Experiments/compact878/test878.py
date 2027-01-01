from compact878 import *
from itertools import permutations,product
A=dict.fromkeys(range(1,5),False)
C=dict.fromkeys(A,True)
H=[(-1,2),(1,-2),(-1,2,3),(-4,-2,1)]
w=Budget()
old=[[3],[1,2],[4]]
p,z=leg(A,C,H,old,2,w)
assert z['counts']==[3]*5
verify(A,C,H,[[1,2],[3,4]],2,w)
for seq in permutations(A):
    s=A
    steps=[[i] for i in seq]
    for g in steps:
        s=toggle(s,g)
        if not valid(s,H):break
    else:assert False
n=0
for sizes in product(range(1,4),repeat=5):
    ids=list(range(sum(sizes)))
    groups={i:[ids.pop() for _ in range(d)] for i,d in enumerate(sizes)}
    deps={i:set() for i in groups}
    path=schedule(groups,deps,3,0,w)
    assert len(path)==min(len(adjacent(p,3)) for p in permutations(groups.values()))
    n+=1
print(z,n,w)
