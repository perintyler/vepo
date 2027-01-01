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
chain=[(1<<i>>1)|((2<<i)&((1<<n)-1)) for i in range(n)]
print(TIP,n,largest)
for graph in (chain,rows):
    groups=[]
    for i in sorted(range(n),key=lambda j:-graph[j].bit_count()):
        for t,m in enumerate(groups):
            if not m&graph[i]:
                groups[t]|=1<<i
                break
        else:groups.append(1<<i)
    print('colored',len(groups),sum(g.bit_count()**2 for g in groups),n*n-sum(g.bit_count() for g in graph))
    assert len(groups)==(2 if graph is chain else largest)
    assert all(not g&graph[i] for g in groups for i in range(n) if g>>i&1)
    for count in (0,1,2,4,10,n):
        subset=rng.sample(range(n),count)
        w=sum(1<<i for i in subset)
        k=sum(g for g in groups if g&w)
        prefix=[Plan((x,),(),()) for i,x in enumerate(files) if k>>i&1]
        for i in subset:prefix.extend(history[files[i]][:rng.randint(1,len(history[files[i]]))])
        assert compose(compile_edits(prefix),continuation(target,{x for i,x in enumerate(files) if k>>i&1}))==target
    try:z=Common(graph)
    except OverflowError:
        print('capped');continue
    print('labels',len(z.tags),(len(z.tags)-1).bit_length())
    for count in (0,1,2,4,10,n):
        subset=rng.sample(range(n),count)
        w=sum(1<<i for i in subset)
        k=z.tests(z.label(w))
        prefix=[Plan((x,),(),()) for i,x in enumerate(files) if k>>i&1]
        for i in subset:prefix.extend(history[files[i]][:rng.randint(1,len(history[files[i]]))])
        assert compose(compile_edits(prefix),continuation(target,{x for i,x in enumerate(files) if k>>i&1}))==target
