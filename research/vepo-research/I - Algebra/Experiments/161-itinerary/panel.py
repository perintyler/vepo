from git_replay import TIP,git,changes
from guards import *
from itinerary import minimum
from collections import defaultdict
edits=defaultdict(list)
commits=git('rev-list','--reverse','--first-parent',TIP).decode().splitlines()
for i,c in enumerate(commits):
    for p,x,y in changes(i and commits[i-1],c):
        if x and y:edits[p].append((x,y))
names=sorted(edits,key=lambda p:-len(edits[p]))
all_arcs=sum((edits[p] for p in names),[])
for p in names[:4]:
    seq=edits[p]
    for mode in (0,1):
        a,b=seq[0][0],seq[-1][1]
        if mode:a,b=b,a
        old={b'a':Guard.PRESENT,b'b':a,b'c':Guard.PRESENT,b'd':Leaf(7,b'new')}
        new={b'a':Leaf(7,b'old'),b'b':Original(b'a'),b'c':b,b'd':Original(b'c')}
        for j,(x,y) in enumerate(all_arcs):
            q=f'f{j}'.encode()
            old[q],new[q]=y,x
        z=Plan(tuple(sorted(old)),tuple(sorted(old.items())),tuple(sorted(new.items())))
        w=minimum(z)
        print(TIP,p,len(seq),mode,len(z.roots),len(w.atoms),list(map(len,w.trails)),flush=True)
