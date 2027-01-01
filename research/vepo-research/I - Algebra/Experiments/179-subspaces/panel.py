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
from subspaces import section,rank,merge,required,size
rng=Random(179)
ids=section()[:n]
rows=[sum(1<<i for i,y in enumerate(ids) if (x&y).bit_count()&1) for x in ids]
print(TIP,n,sum(x.bit_count() for x in rows),size(10),(size(10)-1).bit_length())
for count in (0,1,2,4,7,10,15,50,n):
    writes=rng.sample(range(n),count)
    left=rank(10,[ids[i] for i in writes[::2]])
    right=rank(10,[ids[i] for i in writes[1::2]])
    code=merge(10,left,right)
    k=required(10,code,ids)
    tests=0
    for i in writes:tests|=rows[i]
    assert k==tests
    prefix=[Plan((x,),(),()) for i,x in enumerate(files) if k>>i&1]
    for i in writes:prefix.extend(history[files[i]][:rng.randint(1,len(history[files[i]]))])
    assert compose(compile_edits(prefix),continuation(target,{x for i,x in enumerate(files) if k>>i&1}))==target
    print(count,code,k.bit_count())
