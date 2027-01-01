from linked import linked_difference
from itertools import product
from collections import Counter
from random import Random

def emit(P,x):
    return ''.join(g[0] if len(g)==1 else g[1+x[g[0]]] for g in P)
C=Counter()
def trial(P,Q,n):
    best=min((sum(x) for x in product(range(2),repeat=n) if emit(P,x)!=emit(Q,x)),default=None)
    C['assignments']+=2**n
    for flag in (False,True):
        x=linked_difference(P,Q,nearest=flag,work=C)
        assert (x is None)==(best is None),(P,Q,x,best)
        if x is not None:
            assert emit(P,x)!=emit(Q,x)
            assert not flag or sum(x.values())==best,(P,Q,x,best)
        C['cases']+=1
    C['equal']+=best is None
    C['max']=max(C['max'],best or 0)

stages=[(i,'',w) if b else (i,w,'') for i in range(2) for b in (0,1) for w in 'ab']+[('a',),('b',)]
plans=[p for d in range(3) for p in product(stages,repeat=d)]
for p in plans:
    for q in plans:
        trial(p,q,2)
print('bounded',C)
rng=Random(712)
words=['','a','b','ab','ba','baa','abb']
for _ in range(2000):
    n=rng.randint(1,7)
    p=[(rng.randrange(n),*rng.choices(words,k=2)) for _ in range(rng.randrange(1,14))]
    q=[s for i,x,y in p for s in [(i,x,''),(i,'',y)]]
    if rng.randrange(2):
        rng.shuffle(q)
    trial(p,q,n)
W=[(1,'b',''),(2,'','a'),(1,'','b'),(2,'a','')]
trial([('ba',)]+W,[(0,'ba','')]+W+[(0,'','ba')],3)
print('all',C)
