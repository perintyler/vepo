from unrank754 import *
from attached_rules import TRUE
from repair_rules import valid
from collections import Counter
from itertools import product
from random import Random
from test_source_effects import exhaustive

def trial(args,grid,rng):
    pairs=exhaustive(args,grid)
    m=min((f for d,f in pairs),default=-1)
    low={d for d,f in pairs if f==m}
    expected={d for d,f in pairs if f<=m+1}
    ix=solve(args,Budget())
    if pairs:
        assert ix.count==(len(low),len(expected-low))
        for g,family in enumerate([low,expected-low]):
            actual=set()
            for k in range(ix.count[g]):
                j,d,u,v=walk(ix,Work(),g,k=k)
                assert j==k==walk(ix,Work(),g,d=d,late=True)[0]
                actual.add(d)
            assert actual==family
    else:assert ix is None
    return Counter(cases=1,effects=len(expected))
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
