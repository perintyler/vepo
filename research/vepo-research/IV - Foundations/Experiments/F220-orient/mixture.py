from itertools import product
from collections import Counter
from fractions import Fraction as F
ops=0
panels=[(0,1),(1,2),(2,3),(3,4),(4,0)]
D=2
for u in (1,2,3):
    # rho=1/2. Layer weight upper bound (4/5)^(D*u).
    h=8
    cap=F(4,5)**(D*u)
    w=[min(cap,F(j,10)) for j in range(1,6)]
    W=sum(w)
    assert all(sum(w[i] for i in A)<=1 for A in panels)
    seen=Counter()
    gains=Counter()
    common=Counter()
    guesses=Counter()
    Z2=Counter()
    for signs in product(range(4),repeat=h):
        assert ops<260000
        ops+=1
        level=[0]*5
        wins=[None]*5
        X=[0]*5
        L=[1]*5
        for z in signs:
            a=max(range(5),key=lambda j:(sum(X[i] for i in panels[j]),-level[j],-j))
            level[a]+=1
            for k,i in enumerate(panels[a]):
                sign=2*((z>>k)&1)-1
                X[i]+=sign
                if wins[i] is None:
                    L[i]*=1+F(sign,2)
                    if level[a]==u:wins[i]=a
        guess=max(range(5),key=X.__getitem__)
        if wins[guess] is None:guesses[guess]+=L[guess]
        for i,a in enumerate(wins):
            if a is not None:gains[i]+=L[i]
        for j,A in enumerate(panels):
            if level[j]>=u:
                seen[j]+=1
                for i in A:common[i]+=L[i]
            for i in A:
                for v in A:Z2[i,v]+=L[i]*L[v]
    mass=4**h
    def score(X):return sum(w[i]*X[i] for i in range(5))/mass
    H=F(sum(seen.values()),mass)
    assert score(guesses)**2<=W
    assert score(gains)<=score(common)
    assert score(common)**2<=2*D*W*H
    assert sum(w[i]*w[j]*s for (i,j),s in Z2.items())<=2*D*W*mass
    print(u,W,H,score(guesses),score(gains),score(common),ops,flush=True)
