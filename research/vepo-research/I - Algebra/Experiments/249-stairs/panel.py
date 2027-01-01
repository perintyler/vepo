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
for jobs in (False,True):
    curve,stats=lower(base,m,weights,key,jobs=jobs)
    print(jobs,len(curve),stats,curve,flush=True)
    missing,again=certify(base,m,weights,key,points,jobs=jobs)
    print('missing',missing,flush=True)
    assert stats==again
    from stairs import combine,backward
    rev,counts=lower(*backward(base,m,weights),key,jobs=jobs)
    both=combine(curve,rev,max)
    print("reverse",counts,rev,"both",both,flush=True)
