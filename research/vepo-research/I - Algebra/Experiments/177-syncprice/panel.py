from git_replay import TIP,git,changes
from guards import *
from divide import finish,prepare
from collections import Counter
commits=git('rev-list','--reverse','--first-parent',TIP).decode().splitlines()
ops=[[put(p,y,x or Guard.ABSENT) if y else delete(p,x) for p,x,y in changes(i and commits[i-1],c)] for i,c in enumerate(commits)]
from library import continuation
from syncprice import balanced,clique
from random import Random
rng=Random(177)
chron=[x for row in ops for x in row]
target=compile_edits(chron)
paths=target.roots
n=len(paths)
by={k:[] for k in paths}
for op in chron:
    k,=op.roots
    by[k].append(op)
assert all(row[0].updates() and not row[0].inputs for row in by.values())
assert compile_edits(x for k in paths for x in by[k])==target
print(TIP,n,len(chron),len(target.outputs))
for b in (1,2,4,7,8,13,27,64,432):
    z=balanced(n,b)
    rows=[g for g in z.groups for _ in range(g.bit_count())]
    assert clique(rows)==1<<b
    print(b,z.cost,z.cost-n,z.cost-n*n//b,max(g.bit_count() for g in rows),flush=True)
    cases=[0,(1<<b)-1]+[rng.getrandbits(b) for _ in range(3)]
    for report in cases:
        writes=tested=0;prefix=[]
        for i,k in enumerate(paths):
            if z.label(1<<i)&report:
                tested|=1<<i
                prefix.append(Plan((k,),(),()))
                if not i or rows[i]!=rows[i-1] or rng.randrange(2):
                    writes|=1<<i
                    prefix.extend(by[k][:rng.randint(1,len(by[k]))])
            elif rng.randrange(2):
                prefix.append(Plan((k,),(),()))
        assert z.label(writes)==report and z.tests(report)==tested
        p=compile_edits(prefix)
        c=continuation(target,{k for i,k in enumerate(paths) if tested>>i&1})
        assert compose(p,c)==target
