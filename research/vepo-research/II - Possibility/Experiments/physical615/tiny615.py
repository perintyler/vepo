from headrun615 import *
from random import Random
from contextlib import redirect_stdout
from io import StringIO

def main():
    rng=Random(615)
    w=Work()
    feasible=0
    for k in range(512):
        V=list(range(1,8))
        def row():return tuple(i*rng.choice([-1,1]) for i in rng.sample(V,rng.randint(1,4)))
        C=[row() for _ in range(10)]
        D=[(rng.choice([TRUE,-TRUE,*V]),rng.choice(V)*rng.choice([-1,1])) for _ in range(12)]
        W=[rng.randint(-9,9) for _ in D]
        with redirect_stdout(StringIO()):
            core,terms=reduce(C,D,w)
        best=None
        for x in range(128):
            def sign(t):return (abs(t)==TRUE or bool(x>>(abs(t)-1)&1))==(t>0)
            def check(c):return all(sign(t) for t in c)
            def valid(C):return all(any(sign(t) for t in c) for c in C)
            w.charge('truth',len(C)+len(core)+2*len(D))
            assert valid(C)==valid(core)
            if valid(C):
                assert list(map(check,D))==list(map(check,terms))
                v=sum(a for a,c in zip(W,D) if check(c))
                if best is None or best<v:best=v
        try:
            score,x=maximize(V,core,terms,W,Work())
            assert score==best
            feasible+=1
        except ValueError as e:
            assert str(e)=='unsat' and best is None
    print('tiny',512,feasible,dict(w))
if __name__=='__main__':main()
