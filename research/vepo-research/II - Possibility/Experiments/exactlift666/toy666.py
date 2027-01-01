from build666 import *
from random import Random
from itertools import product
from contextlib import redirect_stdout
from io import StringIO

def tiny():
    rng=Random(666)
    V=set(range(1,6))
    states=[dict(enumerate(bits,1)) for bits in product([False,True],repeat=5)]
    def row():return tuple(i*rng.choice([-1,1]) for i in rng.sample(sorted(V),2))
    total=changed=cases=suboptimal=0
    for k in range(240):
        B={row() for _ in range(2)}
        T={row() for _ in range(4)}-B
        D={j:row() for j in range(3)}
        a=lambda x:frozenset(labels(x,D))
        full=[x for x in states if valid(x,B|T)]
        patterns=set(map(a,full))
        if not full:continue
        fail={frozenset(r for r in T if not valid(x,[r])) for x in states if valid(x,B) and a(x) not in patterns}
        cuts={s for s in fail if not any(t<s for t in fail)}
        H=augmented(B,cuts)
        with redirect_stdout(StringIO()):
            doc=quotient((k,k),V,H,T,D)
        cases+=1
        for x in states:
            if not valid(x,H):continue
            u=restore(V,x,D,doc,False,Work())
            y=restore(V,x,D,doc,True,Work())
            assert u in full and y in full and a(x)==a(y)==a(u)
            if x in full:assert x==y
            d=lambda y:sum(x[j]!=y[j] for j in V)
            suboptimal+=d(y)>min(d(z) for z in full if a(z)==a(x))
            total+=1
            changed+=x!=y
    print("toy",cases,total,changed,suboptimal)
if __name__=='__main__':tiny()
