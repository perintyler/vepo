from relative665 import *
from random import Random
from itertools import product
from repair_rules import valid,labels
import contextlib,io
from law_index import LawIndex
from separate665 import sweep
from dd665 import count
rng=Random(665)
V=set(range(1,6))
states=[dict(enumerate(b,1)) for b in product([False,True],repeat=5)]
def row():return tuple(i*rng.choice([-1,1]) for i in rng.sample(sorted(V),2))
total=0
for k in range(280):
    B={row() for i in range(2)}
    T={row() for i in range(4)}-B
    D={i:row() for i in range(5)}
    p=(-1,k)
    def patterns(F):return {frozenset(labels(x,D)) for x in states if valid(x,F)}
    full=patterns(B|T)
    if not full:continue
    positive=LawIndex(V,B,T,D)
    C={frozenset(positive.options[i] for i in c) for c in positive.cuts}
    with contextlib.redirect_stdout(io.StringIO()):
        cuts,q=chain(p,V,B,T,D,C,solve(p,V,B,T,D,C))
    values,z,peak=sweep(cuts,T,Work())
    assert values==count(cuts,Work())
    legal=[]
    for mask in product([0,1],repeat=len(T)):
        S={r for r,b in zip(sorted(T),mask) if b}
        ok=patterns(B|S)==full
        assert ok==all(c&S for c in cuts)
        if ok:legal.append(len(S))
        total+=1
    n,c,t=values
    assert (n<<(len(T)-len(set().union(*cuts))),c,t)==(len(legal),min(legal),legal.count(min(legal)))
print("small",total)
