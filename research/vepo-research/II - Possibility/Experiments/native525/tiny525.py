from action_code import *
from spelling_cost import Work
from types import SimpleNamespace
from random import Random
from itertools import product
def test():
    rng=Random(525)
    w=Work()
    cols=[0,1,2,1<<15]
    active=sum(cols)
    for _ in range(80):
        F=list(dict.fromkeys(tuple(rng.randint(-2,2) for j in cols) for i in range(3)))
        if len(F)!=3:continue
        f=SimpleNamespace(cubes=[(0,active)],cols=cols)
        g=[(SimpleNamespace(n=10),0,f,F)]
        P=allowed(active,g,w)[10]
        for a,b in product(range(2),repeat=2):
            X=a+2*b
            v=[]
            for i in range(3):
                ok=True
                for hidden in [0,1]:
                    costs=[x+y*a+z*hidden+t*b for x,y,z,t in F]
                    ok &= costs[i]==min(costs)
                v.append(ok)
            for i,ok in enumerate(v):
                assert ok==bool(P[i]>>X&1)
                assert ok==bool(P[i]>>(32764+X)&1)
    print(dict(w))
if __name__=='__main__':test()
