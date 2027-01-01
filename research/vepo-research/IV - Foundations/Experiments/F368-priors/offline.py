from functools import cache
from itertools import combinations_with_replacement as choose
from math import prod
units=0
def charge(k):
    global units
    assert units+k<=750000
    units+=k
def choice(S,Q,i,j):
    charge(1)
    T=S[:i]+S[i+1:]
    w=S[i][j]
    rest=S[i][:j]+S[i][j+1:]
    return w*best(T,Q-1)+best(tuple(sorted(T+(rest,))),Q-1)
@cache
def best(S,Q):
    charge(1)
    if not Q or all(len(x)==1 for x in S):return prod(x[0] for x in S)
    return max(map(max,scores(S,Q)))
def scores(S,Q):
    result=[]
    for i,x in enumerate(S):
        if len(x)==1:continue
        V=[choice(S,Q,i,j) for j in range(len(x))]
        assert V[0]==max(V)
        result.append(V)
    return result

A,B,C=(3,2,2),(8,6,5),(5,4)
for S,Q,idx in [((A,B),1,1),((A,B),2,0),((A,B,C),2,1),(((5,3),(2,1,1)),2,1)]:
    V=[max(row) for row in scores(S,Q)]
    print(S,Q,V,prod(map(sum,S)))
    assert V.count(max(V))==1 and V.index(max(V))==idx

pools=[x[::-1] for n in (2,3) for x in choose(range(1,4),n)]
cases=loss=0
for d in (2,3):
    for S in choose(pools,d):
        for Q in range(1,sum(len(x)-1 for x in S)+1):
            V=[max(row) for row in scores(S,Q)]
            assert best(S,Q)==max(V)
            greedy=[i for i,x in enumerate(S) if all(x[1]*y[0]>=x[0]*y[1] for y in S)]
            cases+=1
            loss+=max(V[i] for i in greedy)<max(V)
print(cases,loss,'units including replay',2*units)
