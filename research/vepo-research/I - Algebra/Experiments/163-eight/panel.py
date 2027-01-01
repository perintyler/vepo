from git_replay import TIP,git,changes,snapshot
from guards import *
from eight import compile_parallel
commits=git('rev-list','--reverse','--first-parent',TIP).decode().splitlines()
jobs=0
seq=depth=edits=0
for i,c in enumerate(commits):
    ops=[put(p,y,x or Guard.ABSENT) if y else delete(p,x) for p,x,y in changes(i and commits[i-1],c)]
    z=compile_edits(ops)
    w=compile_parallel(z)
    jobs+=1;seq+=len(ops);depth+=w.depth;edits+=w.work
print(TIP,'chronological',jobs,seq,depth,edits,flush=True)
tree=snapshot(TIP)
names=sorted(tree)
for opt in (False,True):
    inputs={r+p:Guard.PRESENT for i,p in enumerate(names) for r in [b'a/' if i%2 else b'b/']}
    outputs={p:Original(p) for p in inputs}
    if opt:
        for p in (b'a/0',b'a/1',b'b/0',b'b/1'):inputs[p]=Guard.ANY
    z=Plan((b'a',b'b'),tuple(sorted(inputs.items())),tuple(sorted(outputs.items())))
    w=compile_parallel(z)
    assert compile_edits(a for row in w.layers for a in reversed(row))==z
    print('tree',opt,len(outputs),w.depth,w.work,list(map(len,w.layers)),flush=True)
