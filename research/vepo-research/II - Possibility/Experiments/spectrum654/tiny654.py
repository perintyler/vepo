from joined654 import *
from test649 import exhaustive
from random import Random

def check(n,F,G,D,K):
    X=list(exhaustive(n,F,G,D,K))
    assert X
    V=set(range(1,n+1))
    index=Frontier(F,G,D,K)
    H,blocks=combine(V,F,G,D,K,Work())
    cases={}
    for x,answers in X:
        bits=tuple(x[i] for i in sorted(index.support))
        out=tuple(sorted((k,tuple(sorted(S))) for k,masks in answers.items() for S in masks))
        assert cases.setdefault(bits,out)==out
    assert H==Counter(cases.values())
    assert H==direct(V,F,blocks,Work())[0]
    return H,blocks
if __name__=='__main__':
    H,C=check(4,[],[(-1,),(-3,)],{},[(i,(i,),1) for i in (1,3)]+[(i,(i,i+1),1) for i in (1,3)])
    print('alias',profile(H),[len(b[1]) for b in C],H)
    assert len(H)==8 and all(len(b[1])==3 for b in C)
    rng=Random(654)
    stats=Counter()
    for i in range(240):
        F=[]
        G=[]
        D={}
        K=[]
        for j in (1,3):
            def sign(t):return rng.choice([-1,1])*t
            if rng.randrange(2):F.append((sign(j),sign(j+1)))
            G.append((sign(j),sign(j+1)) if rng.randrange(2) else (sign(j),))
            if rng.randrange(3)==0:D[j]=(sign(j),sign(j+1))
            for _ in range(rng.randrange(4)):
                K.append((j,(sign(j),sign(j+1)),rng.randrange(4)))
        H,C=check(4,F,G,D,K)
        stats['instances']+=1
        stats['merges']+=int(prod(len(b[1]) for b in C)>len(H))
        stats['queries']+=sum(H.values())
        stats['answers']+=len(H)
    print(stats)
