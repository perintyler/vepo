from full718 import *
from random import Random
from test_source_effects import exhaustive
from itertools import product
def trial(args,grid,rng):
    allpairs=exhaustive(args,grid)
    expected={(d,f) for d,f in allpairs if not any(s==d and g<f for s,g in allpairs)}
    ix=Full(args)
    ix.compile()
    ix.domains()
    z=ix.z
    ids=list(range(len(args[-1])))
    tally=Counter(cases=1,effects=len(expected))
    for k in range(10):
        yes={i for i in ids if k and rng.randrange(6)==0}
        no={i for i in ids if k and rng.randrange(5)==0}
        feasible={(d,f) for d,f in expected if yes<=d and not no&d}
        keep={(d,f) for d,f in feasible if not any(t<d and g<=f for t,g in feasible)}
        for reduce,target in [(False,feasible),(True,keep)]:
            root=ix.globalize(ix.constrain(yes,no,reduce))
            got={z.select(root,j) for j in range(z.sizes[root[0]])}
            assert got==target,(args,got,target,yes,no)
        tally["masks"]+=1
        tally["feasible"]+=int(bool(keep))
    return tally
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
    assert restrict(frozenset({frozenset((-1,2))}),{2},Work())[1]==frozenset()
    tally.update(trial(args,[{1:False},{1:True}],rng))
    ix=Full(args)
    ix.compile()
    ix.domains()
    assert ix.total==2 and EffectFamily(*args).count==1
    assert ix.z.select(ix.globalize(ix.constrain({0},set())),0)==({0},1)
    print("tiny",dict(tally))
if __name__=='__main__':tiny()
