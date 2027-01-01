from collections import Counter
from basis import learn_once
from once import _emit
from random import Random
rng=Random(821)
for k,kind in [(128,'distinct'),(128,'periodic'),(128,'mixed'),(512,'commute')]:
    if kind=='distinct':p=[(i,(),(i,)) for i in range(k)]
    if kind=='periodic':p=[(i,(),('a','b') if i%3==0 else (i%2,)) for i in range(k)]
    if kind=='mixed':p=[(i,'aba','') if i%2 else (i,'','a') for i in range(k)]
    if kind=='commute':p=[(i,(),'ab'*(1+i%3)) for i in range(k)]
    names=list(range(k));rng.shuffle(names)
    C=Counter()
    q=learn_once(names,lambda on:_emit(p,on),work=C)
    for _ in range(100):
        on={i for i in names if rng.randrange(2)}
        assert _emit(p,on)==_emit(q,on)
    print(k,kind,C,'all_pairs',1+k+k*(k-1)//2,flush=True)
