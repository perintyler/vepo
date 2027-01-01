from source import *
from stairs import lower,certify
from ast import literal_eval
from pathlib import Path
from ancestral import first_path, arcs
assert all(all(key not in paths for key in prefixes(p)) for p in paths)
idx={x:i for i,x in enumerate(sorted(paths))}
m={e:sum(1<<idx[p] for p,x,y in edits) for e,edits in scripts.items()}
def cost(p,x,y):
    depth=p.count(b'/')+1
    return 2+(depth if y is None else 0) if x else 1+2*depth
weights={e:sum(cost(*x) for x in edits) for e,edits in scripts.items()}
key=0
for e in arcs(first_path(base)):key|=m[e]
points=[literal_eval(line.split(' ',2)[2]) for line in (Path(__file__).parent.parent/'248-conditional'/'panel.txt').read_text().splitlines() if line.startswith('path ')]
assert len(points)==11
print(TIP,len(base),len(m))
from stairs import backward
from cutcurve import check
for rev in (False, True):
    g=(base,m,weights)
    p=points
    if rev:
        g=backward(*g)
        p=[tuple(len(base)-2-i for i in reversed((-1,)+z[:-1])) for z in points]
    for cross in (True,False):
        try:
            answer,counts=check(*g,key,p,cross=cross)
            print(rev,cross,answer,counts,flush=True)
            assert answer is None
        except OverflowError as err:
            print(rev,cross,'capped',err,flush=True)
