import math,sys,itertools,json
from math import comb
print(sys.version)
N=64
D=math.factorial(N)
schedules=0
hit=[[comb(N-k-1,s-1)*(D//comb(N,s)) for s in range(1,N+1)] for k in range(26)]
tail=[s*comb(N-26,s)*(D//comb(N,s)) for s in range(1,N+1)]
bad=D+26*(D//N)
def score(w):
    global schedules
    schedules+=1
    assert schedules*N<=3000000 and sum(w)==26
    q=tail.copy()
    i=0
    for n in w:
        q=[x+n*y for x,y in zip(q,hit[i])]
        i+=n
    return max(bad,max(q)),q
def enumerate5():
    for cut in itertools.combinations(range(1,26),4):
        yield [r-l for l,r in zip((0,)+cut,cut+(26,))]
best=None
ties=[]
for w in enumerate5():
    value,q=score(w)
    assert q[0]==D and q[-1]==w[0]*D
    if best is None or best>value:
        best=value
        ties=[]
    if value==best:ties.append((w,[j+1 for j,x in enumerate(q) if x==value]))
print(best,len(ties),ties)
