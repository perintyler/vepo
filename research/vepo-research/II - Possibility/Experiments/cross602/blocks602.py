from parts602 import *
from math import prod
def table(dag,F,S,w):
    O=sorted(bits(S))
    d,Q=reorder(dag,F,O)
    w.charge('table',1<<len(O),400000)
    w.charge('cells',(len(d.nodes)+len(Q))<<len(O))
    return [direct(d,Q,x) for x in range(1<<len(O))]
def submasks(x):
    a=x
    while a:
        yield a
        a=(a-1)&x
    yield 0
def measure(V,x,w):
    w.charge('signatures',len(V))
    rest=list(submasks(x^(len(V)-1)))
    return len({tuple(V[a|b]-V[a] for b in rest) for a in submasks(x)})
def main():
    p,D,dag,b,Q,ix=read()
    rng=Random(602)
    w=Work()
    M,L=parts(dag,Q,D,12)
    boundary=[1]*len(D)
    prefix=[]
    counts=[]
    for S,F in L:
        if S.bit_count()<2:continue
        V=table(dag,F,S,w)
        O=list(bits(S))
        n=len(O)
        stats={x:measure(V,x,w) for x in ({(1<<k)-1 for k in range(n+1)}|set(range(1<<n) if n<=9 else [rng.randrange(1<<n) for _ in range(320)]))}
        for i in range(len(D)):
            boundary[i]*=stats[(1<<sum(j<=i for j in O))-1]
        x=max(sorted(stats),key=stats.get)
        counts.append(stats[x])
        prefix.extend(D[O[j]] for j in bits(x))
        print('block',[D[i] for i in O],stats[x],max(stats[(1<<k)-1] for k in range(n+1)))
    print('free',prod(counts),counts,sorted(prefix))
    print('source',max(boundary),D[boundary.index(max(boundary))])
    print(dict(w))
if __name__=='__main__':main()
