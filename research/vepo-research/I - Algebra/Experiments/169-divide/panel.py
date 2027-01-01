from git_replay import TIP,git,changes
from guards import *
from divide import finish,prepare
from collections import Counter
commits=git('rev-list','--reverse','--first-parent',TIP).decode().splitlines()
ops=[[put(p,y,x or Guard.ABSENT) if y else delete(p,x) for p,x,y in changes(i and commits[i-1],c)] for i,c in enumerate(commits)]
jobs=[compile_edits(w) for w in ops]
for n in (8,32):
    c=Counter()
    for base in range(0,len(jobs),n):
        row=jobs[base:base+n]
        target=compile_edits(row)
        assert target
        c['windows']+=1
        for i,p in enumerate(row):
            rest=compile_edits(row[:i]+row[i+1:])
            for k,f,rotation in [('first',finish(p,target),compose(p,rest)),('last',prepare(p,target),compose(rest,p))]:
                if rotation==target:
                    assert f
                    c[k+'rot']+=1
                if f:
                    c[k]+=1
                    c[k+'raw']+=sum(map(len,ops[base:base+len(row)]))-len(ops[base+i])
                    c[k+'updates']+=len(f.updates())
                    c[k+'roots']+=len(f.roots)
                    if rotation!=target and c[k+'example']==0:
                        c[k+'example']=1
                        print(n,k,base,base+i,commits[base+i],len(p.roots),len(f.updates()),len(f.roots))
    print(TIP,n,c,flush=True)
