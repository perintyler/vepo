from collections import Counter
from itertools import product
from random import Random
from sparse import linked_bound
from split import optimize_linked
from once import _emit

rng=Random(761)
C=Counter()
for _ in range(2000):
    h=rng.randrange(1,6)
    e=rng.randrange(0,5)
    stages=[(i,*rng.choices(['','a','b','ab'],k=2)) for i in [0,1,2]+rng.choices([0,1,2],k=rng.randrange(4))]
    w=Counter()
    opt=optimize_linked(stages,h,extra=e,work=w)
    vals=[linked_bound(stages,h,extra=e,discount=d,work=C) for d in (0,h+e,(h+e)//2)]
    assert max(vals)<=w['cost'],(stages,h,e,vals,w)
    C.update(cases=1,base=vals[0]==w['cost'],full=vals[1]==w['cost'],any=max(vals)==w['cost'])
print(C)
