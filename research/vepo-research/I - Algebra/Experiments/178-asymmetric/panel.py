from git_replay import TIP,git,changes
from guards import *
from divide import finish,prepare
from collections import Counter
commits=git('rev-list','--reverse','--first-parent',TIP).decode().splitlines()
ops=[[put(p,y,x or Guard.ABSENT) if y else delete(p,x) for p,x,y in changes(i and commits[i-1],c)] for i,c in enumerate(commits)]
from asymmetric import optimize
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
print(TIP,n)
for control in (False,True):
    costs=[]
    for i,x in enumerate(files):
        for j in range(max(i-2,0),min(i+3,n)):
            if i!=j:
                d=first[files[j]]-first[x]
                costs.append((i,j,2+abs(d) if control else 1+max(d,0)))
    for mode in ('groups','merge','static'):
        z=optimize(n,costs,mode)
        rows=z.rows()
        print(control,mode,sum(w for _,_,w in costs),z.cost,z.transitions,z.template,sum(x.bit_count() for x in rows),flush=True)
        assert z.cost==sum(w for i,j,w in costs if rows[i]>>j&1)
        for count in (0,1,2,4,100,n):
            writes=sum(1<<i for i in rng.sample(range(n),count))
            tests=0
            for i,row in enumerate(rows):
                if writes>>i&1:tests|=row
            k=z.masks()[z.report(writes)]
            assert writes&~k==k&~tests==0
            prefix=[Plan((x,),(),()) for i,x in enumerate(files) if tests>>i&1]
            for i,x in enumerate(files):
                if writes>>i&1:prefix.extend(history[x][:rng.randint(1,len(history[x]))])
            assert compose(compile_edits(prefix),continuation(target,{x for i,x in enumerate(files) if k>>i&1}))==target
