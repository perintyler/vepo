from overlap723 import *
def query(ix,y,n):
    a=Split(ix,1).run(y,n)
    assert a==Split(ix,0).run(y,n)==dense(ix,y,n)
    return a
from random import Random
from test_source_effects import exhaustive
from itertools import product
def trial(args,grid,rng):
    allpairs=exhaustive(args,grid)
    expected={(d,f) for d,f in allpairs if not any(s==d and g<f for s,g in allpairs)}
    ix=Reform(args)
    for d,f in expected:
        assert query(ix,d,set(range(len(args[-1])))-d)==(1,f,f,1)
    ids=list(range(len(args[-1])))
    tally=Counter(cases=1,effects=len(expected))
    for k in range(10):
        yes={i for i in ids if k and rng.randrange(6)==0}
        no={i for i in ids if k and rng.randrange(5)==0}
        feasible={(d,f) for d,f in expected if yes<=d and not no&d}
        goal=None
        if feasible:
            best=min(f for d,f in feasible)
            goal=len(feasible),sum(f for d,f in feasible),best,sum(f==best for d,f in feasible)
        assert query(ix,yes,no)==goal
        tally["masks"]+=1
        tally["feasible"]+=int(bool(feasible))
    return tally
def tiny():
    p=Prop([{1},{1,2},{1,-2}],Work())
    assert p.simplify()=={frozenset([1])}
    # h implies two visible zeros. All four projected assignments are feasible.
    # h true is cheaper on 00. The not-h overlap must retain its own fee.
    from types import SimpleNamespace
    for fees in [Counter({-3:5}),Counter({3:5}),Counter()]:
        a=SimpleNamespace(bad=False,base=0,V={1,2,3},visible={1,2},on=set(),channels={0:1,1:2},
             cost=fees,rows={frozenset([-3,-1]),frozenset([-3,-2])})
        ix=Split(a,1)
        t=ix.run()
        assert ix.w['overlaps']==1 and t==dense(a)
        print('star',sorted(fees.items()),t)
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
    print("tiny",dict(tally))
if __name__=='__main__':tiny()
