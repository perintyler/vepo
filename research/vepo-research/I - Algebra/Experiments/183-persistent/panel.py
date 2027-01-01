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
from persistent import optimize
from progress import _bits
z=layered(rows,anchors)
weights=[0]*n
for g in z.groups:
    t=min(first[files[i]] for i in _bits(g))+1
    for i in _bits(g):weights[i]=t
print(TIP,n,len(z.groups),sum(weights))
full=(1<<n)-1
checks=[Plan((p,),(),()) for p in files]
stop={}
current=compile_edits(checks)
writes=0
for t in range(len(ops)+1):
    if t:
        current=compose(current,compile_edits(ops[t-1]))
        writes|=sum(1<<index[op.roots[0]] for op in ops[t-1])
    stop[t]=writes,current
for b in (133,134,144,160,192,256,432):
    baseline=optimize(z.groups,[1]*n,1<<b)
    protocol=optimize(z.groups,weights,1<<b)
    loss=0
    for t,(writes,prefix) in stop.items():
        k=protocol.bypass(protocol.label(full,writes))
        assert k==protocol.keep|z.tests(z.label(writes))
        loss+=n-k.bit_count()
        if t in (0,40,123,249):
            assert compose(prefix,continuation(target,{files[i] for i in _bits(k)}))==target
    assert loss==sum(weights)-protocol.gain
    print(b,baseline.gain,protocol.keep.bit_count(),protocol.gain,loss,protocol.transitions,flush=True)
