from intern732 import *
from itertools import product
from random import Random
from test_source_effects import exhaustive

def trial(args,grid,rng):
    expected={d for d,f in exhaustive(args,grid)}
    assert solve(args,Work())==len(expected)
    return Counter(cases=1,effects=len(expected))
def tiny():
    j=TRUE+1
    ix=Compact(Work())
    rows=frozenset({frozenset((1,j))})
    assert ix.run({j},rows)==2 and ix.run({j},rows,{j})==1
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
