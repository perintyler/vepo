from git_replay import TIP,git,changes
from guards import *
from divide import finish,prepare
from collections import Counter
commits=git('rev-list','--reverse','--first-parent',TIP).decode().splitlines()
ops=[[put(p,y,x or Guard.ABSENT) if y else delete(p,x) for p,x,y in changes(i and commits[i-1],c)] for i,c in enumerate(commits)]
jobs=[compile_edits(w) for w in ops]
from attached import History
from progress import _bits
h=History(jobs)
F=[i for i,g in enumerate(h.groups) if g]
d=h.base.index.down
def graph(seq):
    return [sum(1<<k for k,j in enumerate(seq) if not (d[i]>>j|d[j]>>i)&1) for i in seq]
