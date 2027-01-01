from itertools import product
from fractions import Fraction as F
from random import Random
from math import prod
from collections import Counter
from reads import Read,certify,circle
rng=Random(149)
def tree(left):
    if not left or (len(left)<4 and rng.randrange(3)==0):
        return bool(rng.randrange(2))
    i=rng.choice(left)
    others=[j for j in left if j!=i]
    return Read(i,tree(others),tree(others))
def accepts(root,x):
    while isinstance(root,Read):
        root=root.one if x[root.index] else root.zero
    return not root
words=list(product((0,1),repeat=4))
stats=Counter()
for k in range(256):
    def label(t):
        if type(t) is bool:
            return bool(rng.randrange(2))
        return Read(t.index,label(t.zero),label(t.one))
    left,right=Read(2,True,False),Read(3,False,True)
    choices=(Read(0,left,right),Read(0,right,left),Read(1,left,right),Read(1,right,left))
    trees=tuple(label(t) for t in (choices if k<128 else circle(4)))
    odds=tuple(rng.randrange(1,8) for _ in range(4))
    den=prod(1+b for b in odds)
    rows=[(prod(b**v for b,v in zip(odds,x)),[accepts(t,x) for t in trees]) for x in words]
    masses=tuple(F(sum(m for m,b in rows if b[i]),den) for i in range(4))
    joint=F(sum(m for m,b in rows if all(b)),den)
    c=certify(4,trees,masses)
    assert joint<=c.miss and joint**c.divisor.numerator<=prod(masses)**c.divisor.denominator
    stats['zero joint' if joint==0 else 'possible']+=1
    stats['cover' if c.passes else 'uncovered']+=1
    stats['improved' if c.divisor<c.static else 'static']+=1
print(stats)
