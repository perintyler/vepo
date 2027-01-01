from winding240 import *
from fixed239 import build
from atomic_groups import Groups
from collections import Counter

for m in [2,3,4,5,6,7,8,9,10,11,13,17,19,23,29,31,37]:
    g,A,b,_=build([0]*(m-1)+[1])
    v,F,L,*counts=proof(g,[1]*len(g.ids),A,1)
    print('ring',m,v,F,L,counts)
    assert v==b and L==m

def oracle(g,s,A,k):
    v,F,L,*counts=proof(g,s,A,k)
    I=[x for x in range(g.universe+1)if all(not g.pred[b]&~x for b in bits(x))]
    R=[[dot(r,x)for x in I]for r in A]
    dist=[[k*changes(s,x,y)for y in I]for x in I]
    state=tuple([0]*len(I))
    seen={}
    best=[]
    while state not in seen:
        if len(seen)>=5000:raise OverflowError
        seen[state]=len(best)
        best.append(max(state))
        for row in R:
            w.charge('dp',len(I)**2)
            state=[a+max(u-c for u,c in zip(state,d))for a,d in zip(row,dist)]
        state=tuple(z-v for z in state)
    start=seen[state]
    tail=best[start:]
    assert all(a==tail[(i+L)%len(tail)]for i,a in enumerate(tail))
    return start,len(tail),L
rng=Random(240)
w=Work()
stat=Counter()
for i in range(96):
    d=rng.randint(1,4)
    s=[rng.randint(1,4)for j in range(d)]
    g=Groups(list(range(d)),[(-j-1,b+1)for j in range(d)for b in range(j)if rng.randrange(3)==0])
    A=[[rng.randint(-8,8)for j in range(d)]for t in range(rng.randint(1,6))]
    stat[oracle(g,s,A,rng.randint(0,5))]+=1
print(w,stat)
