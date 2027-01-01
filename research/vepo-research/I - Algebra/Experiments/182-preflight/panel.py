from git_replay import TIP,git,changes
from guards import *
from divide import finish,prepare
from collections import Counter
commits=git('rev-list','--reverse','--first-parent',TIP).decode().splitlines()
ops=[[put(p,y,x or Guard.ABSENT) if y else delete(p,x) for p,x,y in changes(i and commits[i-1],c)] for i,c in enumerate(commits)]
from random import Random
from library import continuation
rng=Random(178)
first={}
history={}
for j,row in enumerate(ops):
    for op in row:
        p,=op.roots
        first.setdefault(p,j)
        history.setdefault(p,[]).append(op)
files=sorted(first,key=lambda p:(first[p],p))
n=len(files)
target=compile_edits(x for row in ops for x in row)
from polarity import Common
rng=Random(180)
index={k:i for i,k in enumerate(files)}
rows=[0]*n
largest=0
for job in ops:
    mask=sum(1<<index[x.roots[0]] for x in job)
    largest=max(largest,len(job))
    for x in job:
        i=index[x.roots[0]]
        rows[i]|=mask ^ (1<<i)
from equitable import layered
rng=Random(181)
anchors=sum(1<<index[x.roots[0]] for x in max(ops,key=len))
from preflight import Preflight
z=layered(rows,anchors)
print(TIP,n,len(z.groups),z.cost)
rng=Random(182)
for t in (0,1,132,133,134,431,432):
    f=Preflight(z.groups,t)
    print(t,(f.size-1).bit_length(),f.bypass(f.label(f.full,0)).bit_count())
    for c in (0,1,25,432):
        subset=rng.sample(range(n),c)
        w=sum(1<<i for i in subset)
        x=f.full if not c else z.tests(z.label(w))|rng.getrandbits(n)
        tag=f.label(x,w)
        assert f.merge(f.label(x,0),f.label(z.tests(z.label(w)),w))==tag
        k=f.bypass(tag)
        prefix=[Plan((p,),(),()) for i,p in enumerate(files) if x>>i&1]
        for i in subset:prefix.extend(history[files[i]][:rng.randint(1,len(history[files[i]]))])
        assert compose(compile_edits(prefix),continuation(target,{p for i,p in enumerate(files) if k>>i&1}))==target
