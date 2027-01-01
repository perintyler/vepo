from git_replay import TIP,git,changes
from guards import *
from divide import finish,prepare
from collections import Counter
commits=git('rev-list','--reverse','--first-parent',TIP).decode().splitlines()
ops=[[put(p,y,x or Guard.ABSENT) if y else delete(p,x) for p,x,y in changes(i and commits[i-1],c)] for i,c in enumerate(commits)]
jobs=[compile_edits(w) for w in ops]
from unions import Recovery
from progress import Progress
from random import Random
rng=Random(176)
base=Progress(jobs)
keys=sorted(base.first)
tests=[Plan((k,),(),()) for k in keys]
assert not base.target.inputs
print(TIP,len(keys),len(jobs),len(set(base.first.values())))
for mode in ('ordinary','independent','global'):
    check=[] if mode=='ordinary' else tests
    batch=check+jobs
    edges=[] if mode!='global' else [(i,len(keys)+j) for i in range(len(keys)) for j in set(base.first.values())]
    code=Recovery(batch,edges)
    assert code.target==base.target
    print(mode,len(edges),len(code.jobs),len(code.rank),code.code.nodes,flush=True)
    def ideal():
        x=0
        for i in rng.sample(range(len(batch)),rng.randint(0,20)):
            x|=code.down[i]
        return x
    sample=[(0,(1<<len(batch))-1)]+[(ideal(),ideal()) for _ in range(12)]
    for x,y in sample:
        assert code.merge(code.tag(x),code.tag(y))==code.tag(x|y)
        for I in (x,y):
            prefix=compile_edits(p for i,p in enumerate(batch) if I>>i&1)
            assert compose(prefix,code.repair(code.tag(I)))==base.target
