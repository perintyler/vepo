from augment644 import *
def powers(S):
    for i in range(len(S)+1):
        yield from map(frozenset,combinations(S,i))
def tiny():
    W={i:1 for i in [1,2,4,8]}
    # a,b,c,d. B forbids c,d and simultaneous a,b.
    Z,K=robust(W,[3,9,6,12],[3,4,8],Work())
    assert best(W,Z,K,Work())[0]==0
    Z,K=robust(W,[12],[4,8],Work())
    assert best(W,Z,K,Work())[:2]==(1,2)
    rng=Random(644)
    X=[dict(enumerate(v,1)) for v in product([False,True],repeat=6)]
    def lit():return rng.choice([1,-1])*rng.randint(1,6)
    def row():return tuple(set(lit() for _ in range(rng.randint(1,3))))
    n=hits=multi=0
    for _ in range(1000):
        F=[row() for _ in range(4)]
        R=[row() for _ in range(3)]
        D={i:(lit(),lit()) for i in range(6)}
        D[6]=D[0]
        D[7]=D[1]
        old={frozenset(labels(x,D)) for x in X if valid(x,F)}
        fault={frozenset(labels(x,D)) for x in X if valid(x,F+R)}
        if not fault:continue
        n+=1
        a,b=Projection(X[0],F,D),Projection(X[0],F+R,D)
        L,W,A,B=refine(a,b)
        Z,K=robust(W,A,B,Work())
        missing=D.keys()-set().union(*fault)
        assert missing=={j for j in L if L[j]&Z}
        allowed=[]
        for U in powers(missing):
            mask=sum({L[j] for j in U})
            direct=all(any((S|U)<=T for T in old) for S in fault)
            assert allows(K,mask)==direct
            if direct:allowed.append(U)
            hits+=1
        optimum=max(map(len,allowed))
        count=sum(len(U)==optimum for U in allowed)
        multi+=count>1
        d,k,v,total=best(W,Z,K,Work())
        assert (d,k)==(optimum,count)
        assert {j for j in L if L[j]&v} in allowed
        assert total==sum(not any(U<T for T in allowed) for U in allowed)
    print("tiny",n,hits,multi)
if __name__=='__main__':tiny()
