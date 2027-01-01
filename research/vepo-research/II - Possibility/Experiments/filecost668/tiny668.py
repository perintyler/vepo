from prepare668 import *
from itertools import product
from random import Random

def tiny():
    rng=Random(668)
    V=set(range(1,7))
    universe=[frozenset(i for i,b in zip(sorted(V),bits) if b) for bits in product([0,1],repeat=6)]
    def term():return rng.choice([*range(1,7),*range(-6,0),TRUE,-TRUE])
    total=0
    for _ in range(320):
        x={i:bool(rng.randrange(2)) for i in V}
        B={tuple(i*rng.choice([-1,1]) for i in rng.sample(sorted(V),2)) for _ in range(5)}
        K=[(rng.randrange(4),j,term(),term(),rng.randrange(1,40)) for j in range(12)]
        feasible={s:price(V,K,x,s) for s in universe if valid(toggle(x,s),B)}
        F=flips(B,set(),{},x)
        G,P,L=extension(V,F,K,x)
        for mode in [0,1]:
            a,b=((sum(L.values())+1)*7,7) if not mode else (7,(len(P)+1)*7)
            weights={i:1 for i in V}|{i:a for i in P.values()}|{i:n*b for i,n in L.items()}
            node=weighted(G,weights,Work())
            if not feasible:
                assert node is None
                continue
            best=min(feasible.values(),key=lambda e:(e[mode],e[1-mode],e[2]))
            options={s for s,z in feasible.items() if z==best}
            assert node[1]==len(options) and {select(node,i)&V for i in range(node[1])}==options
            assert node[0]==best[0]*a+best[1]*b+best[2]
            total+=1
    print('checked',total)
if __name__=='__main__':tiny()
