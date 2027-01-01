from random import Random
from interleaving import Chains as Old
from quotient import Chains as New
from itertools import product
import sys
rng=Random(277)
for _ in range(1216):rng.randrange(1<<31)
reserved=24*60000+200*2*270
assert reserved<=1600000
print('reserve',reserved)
trials=0
def evidence(M,word,q,seed):
    def explain(p):
        selected={x for chain,n in zip(M.chains,p) for x in chain[:n]}
        return next(((x,y) for d in range(M.span,0,-1) for x,y in zip(word,word[d:]) if x not in selected and y in selected),None)
    return tuple((p,explain(p)) for p in M.sample(q,seed))
def compare(chains,w,word,q,seed):
    global trials
    old,new=Old(chains,w),New(chains,w)
    data=evidence(old,word,q,seed)
    results=[]
    for m in (old,new):
        try:answer=m.analyze(data)
        except ValueError as err:
            if '60000' not in str(err):raise
            answer=None
        trials+=answer.transitions if answer else 60000
        results.append(answer)
    if all(results):
        a,b=results
        assert a.words==b.words and a.support==b.support and a.missing==b.missing
    return results
chains=tuple(tuple(f'{i}.{j}' for j in range(4)) for i in range(4))
for j in range(12):
    z=sum((rng.sample(range(4),4) for _ in range(4)),[])
    seq=[iter(c) for c in chains]
    word=tuple(next(seq[i]) for i in z)
    a,b=compare(chains,7,word,12,rng.randrange(1<<31))
    print(j,a and a.transitions,b and b.transitions,b and b.words,b and len(b.missing))
chains=tuple(tuple(f'{i}.{j}' for j in range(2)) for i in range(3))
for j in range(200):
    z=rng.sample(range(3),3)*2
    seq=[iter(c) for c in chains]
    word=tuple(next(seq[i]) for i in z)
    a,b=compare(chains,rng.choice([3,4,5,6]),word,rng.randrange(0,9),rng.randrange(1<<31))
    assert max(a.transitions,b.transitions)<=270
assert trials<=reserved
print('total',trials)
