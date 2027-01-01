from tie736 import *
from attached_rules import TRUE
from repair_rules import valid
from collections import Counter
from itertools import product
from random import Random
from test_source_effects import exhaustive

def trial(args,grid,rng):
    raw=exhaustive(args,grid)
    best=min((f for _,f in raw),default=None)
    expected={d for d,f in raw if f==best}
    z=solve(args,Limit())
    if z!=((best,len(expected)) if expected else None):
        print(args,raw,best,z)
        print(problem(args,Limit()))
        raise AssertionError()
    return Counter(cases=1,ties=len(expected))
def tiny():
    rng=Random(718)
    V=range(1,5)
    grid=[dict(zip(V,s)) for s in product([False,True],repeat=4)]
    def t():return rng.choice([*V,*(-i for i in V),TRUE,-TRUE])
    tally=Counter()
    for _ in range(399):
        x=rng.choice(grid)
        B={r for r in [(t(),t()) for i in V] if valid(x,[r])}
        F=B|{(t(),t()) for i in range(rng.randrange(5))}
        K=[(rng.randrange(3),(t(),t()),rng.randrange(1,4)) for j in range(8)]
        D={0:K[0][1]}
        tally.update(trial((x,B,F,D,K),grid,rng))
    args=({1:False},set(),set(),{},[(0,(1,TRUE),1)])

    tally.update(trial(args,[{1:False},{1:True}],rng))
    print("tiny",dict(tally))
if __name__=='__main__':tiny()
