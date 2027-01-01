from work import account,Work
from git_replay import Index,fold
from guards import Leaf
from collections import Counter
from itertools import product, pairwise, combinations_with_replacement
p=b'd/e/f'
a=Leaf(0o100644,b'v')
b=Leaf(0o100755,b'v')
nwords=nschedules=0
for n in range(1,6):
    for states in product([None,a,b],repeat=n+1):
        if any(s is t is None for s,t in pairwise(states)): continue
        edits=[(p,s,t) for s,t in pairwise(states)]
        z=account([[e] for e in edits])
        nwords+=1
        for x in combinations_with_replacement(range(3),n):
            idx=Index()
            if states[0]:
                idx.change(p,states[0])
                idx.work.clear()
            roots=0
            for k in sorted(set(x)):
                block=fold([e for i,e in zip(x,edits) if i==k],Counter())
                assert idx.execute(block)
                roots+=len(block.roots)
            assert idx.files.get(p)==states[-1]
            assert Work(roots,**idx.work)==z.price(x)
            nschedules+=1
print(nwords,nschedules)
z=account([[(p,s,t)] for s,t in pairwise([None,a,b,a])])
for x in combinations_with_replacement(range(3),3):
    d=sum(abs(k-i) for i,k in enumerate(x))
    w=z.price(x)
    print(x,d+w.roots,d+w.write)
    assert d+w.roots>=3
