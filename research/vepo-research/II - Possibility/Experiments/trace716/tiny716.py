from main716 import *
from tiny706 import truthset
from itertools import product

def check(args,grid):
    x,B,F,D,K=args
    family=EffectFamily(*args)
    expected=truthset(*args,grid)
    z=family.diagram
    assert family.count==len(expected)
    obs={j:q for j,(_,q,n) in enumerate(K)}
    for d,f in expected:
        c,u,y=family.recover(d,Work())
        assert c==f==sum(u[i]!=y[i] for i in x)
        assert valid(u,B) and valid(y,F)
        assert labels(u,obs)==labels(x,obs)==labels(y,obs)^d
        assert labels(u,D)==labels(y,D)
    for bad in [{-1},{len(K)},{True},set(range(len(K)))]:
        if frozenset(bad) in {d for d,f in expected} and all(type(i) is int for i in bad):continue
        try:family.recover(bad,Work())
        except ValueError:pass
        else:raise AssertionError
    return len(expected)
def tiny():
    V=range(1,6)
    grid=[dict(zip(V,s)) for s in product([False,True],repeat=5)]
    rng=Random(7160)
    def term():return rng.choice([*V,*(-i for i in V),TRUE,-TRUE])
    total=0
    for _ in range(300):
        x=rng.choice(grid)
        B={r for r in [(term(),term()) for i in V] if valid(x,[r])}
        F=B|{(term(),term()) for i in range(3)}
        chunks=[(rng.randrange(3),(term(),term()),rng.randrange(1,7)) for i in range(10)]
        D={0:chunks[0][1]}
        total+=check((x,B,F,D,chunks),grid)
    print('tiny',total)
def obstruct():
    x=dict.fromkeys(range(1,7),False)
    B={(-5,1,2),(-6,1,2)}
    F=B|{(1,2),(-1,-2),(3,4),(-3,-4),(5,6),(-5,-6)}
    K=[(0,(i,TRUE),1) for i in range(1,5)]
    grid=[dict(zip(x,s)) for s in product([False,True],repeat=6)]
    for rule in [{(-1,-3,5),(-5,1),(-5,3)},{(-1,5),(-3,5),(-5,1,3)}]:
        args=(x,B,F|rule,{},K)
        assert check(args,grid)==4
        run("obstruction",args)
if __name__=='__main__':tiny();obstruct()
