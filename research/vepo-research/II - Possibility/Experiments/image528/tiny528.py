from sub528 import *
from random import Random
from itertools import product
rng=Random(528)
def sat(R,X):return all(any(X[abs(i)]==(i>0) for i in r) for r in R)
def complete(stack,Y):
    X=Y.copy()
    for j,A in reversed(stack):
        X[j]=False
        if not sat(A,X):X[j]=True
    return X
def main():
    w=Work()
    total=0
    for trial in range(240):
        n=rng.randint(2,7)
        V=list(range(1,n+1))
        C=[tuple(i*rng.choice([-1,1]) for i in rng.sample(V,rng.randint(1,min(n,4)))) for _ in range(rng.randrange(8))]
        occ={i:[i] for i in V[:n-1]}
        arcs={}
        for i in V[1:-1]:
            p=rng.randrange(1,i)
            arcs[i]=[(p,rng.choice([p,-p]))]
            if rng.randrange(3)==0:occ[i].append(p)
        O,H,R,A,M=encode(V,C,{1},occ,arcs)
        F,stack=forget2(H,R,w)
        obs=set()
        for x in product([False,True],repeat=n):
            X=dict(zip(V,x))
            if not sat(C,X):continue
            live={1}
            for i,[(p,g)] in arcs.items():
                if p in live and X[p]==(g>0):live.add(i)
            obs.add(tuple(i for i,P in occ.items() if live.intersection(P) and X[i]))
        out=[]
        for y in product([False,True],repeat=len(O)):
            Y=dict(zip(sorted(O),y))
            if sat(F,Y):
                out.append(tuple(i for i in occ if Y[i]))
                assert sat(R,complete(stack,Y))
        assert sorted(obs)==sorted(out)
        total+=len(obs)
    print(total,dict(w))
if __name__=='__main__':main()
