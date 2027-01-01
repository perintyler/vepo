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
print(TIP,n,largest,max(x.bit_count() for x in rows))
z=layered(rows,anchors)
if z is None:print('abstain');quit()
print(z.cost,sorted(Counter(g.bit_count() for g in z.groups).items()))
print(*z.groups)
for count in (0,1,2,4,32,133,n):
    subset=rng.sample(range(n),count)
    w=sum(1<<i for i in subset)
    k=z.tests(z.label(w))
    prefix=[Plan((x,),(),()) for i,x in enumerate(files) if k>>i&1]
    for i in subset:prefix.extend(history[files[i]][:rng.randint(1,len(history[files[i]]))])
    assert compose(compile_edits(prefix),continuation(target,{x for i,x in enumerate(files) if k>>i&1}))==target
    print(count,k.bit_count(),n-k.bit_count())
