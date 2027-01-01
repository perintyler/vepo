from git_replay import TIP,git,changes
from guards import *
from divide import finish,prepare
from collections import Counter
commits=git('rev-list','--reverse','--first-parent',TIP).decode().splitlines()
ops=[[put(p,y,x or Guard.ABSENT) if y else delete(p,x) for p,x,y in changes(i and commits[i-1],c)] for i,c in enumerate(commits)]
jobs=[compile_edits(w) for w in ops]
from itertools import combinations
from library import nested,box
for n in (8,32,249):
    c=Counter()
    for b in range(0,len(jobs),n):
        seq=[Plan()]
        for a in jobs[b:b+n]:seq.append(compose(seq[-1],a))
        t=seq[-1]
        z=nested(seq,t)
        boxes=[box(p,t) for p in seq]
        c['cases']+=len(seq)
        c['library']+=len(z.repairs)
        c['bits']=max(c['bits'],(len(z.repairs)-1).bit_length())
        c['rawbits']=max(c['rawbits'],(len(seq)-1).bit_length())
        c['entries']+=sum(len(x.roots) for x in z.repairs)
        for i,j in combinations(z.witnesses,2):
            assert boxes[i].conflicts(boxes[j])
            c['incompatible']+=1
    print(TIP,n,c,flush=True)
