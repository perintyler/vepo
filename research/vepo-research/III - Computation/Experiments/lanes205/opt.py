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
best=min((score(w)[0],w) for w in enumerate5())
print('best',best)
widths=dict(one=[26],flat=[6,5,5,5,5],geom=[1,2,4,8,11],best=best[1],seq=[1]*26)
for k,w in widths.items():
    a,q=score(w)
    print(k,w,a/D,q.index(max(q))+1,max(q)/D,'panel', (4*bad+8*q[0]+q[3]+q[15]+q[31])/D)
print('cells',schedules*N)
print(json.dumps(widths))
