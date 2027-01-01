from source import *
from guards import apply,compose,Plan
from git_replay import Index
from ancestral import first_path,arcs
from conditional import frontier
from depthroute import frontier as unit
from progress import _bits
assert all(all(key not in paths for key in prefixes(p)) for p in paths)
idx={x:i for i,x in enumerate(sorted(paths))}
m={e:sum(1<<idx[p] for p,x,y in edits) for e,edits in scripts.items()}
def cost(p,x,y):
    depth=p.count(b'/')+1
    return 2+(depth if y is None else 0) if x else 1+2*depth
weights={e:sum(cost(*x) for x in edits) for e,edits in scripts.items()}
fp=first_path(base)
key=0
for e in arcs(fp):key|=m[e]
from offsets import curve
from ast import literal_eval
from pathlib import Path
expected=tuple(literal_eval(next(x for x in (Path(__file__).parent.parent/'248-conditional'/'panel.txt').read_text().splitlines() if x.startswith("True 11")).split(") ",1)[1]))
may={-1:0}
must={-1:0}
for j,row in enumerate(base):
    must[j],may[j]=key,0
    for i in row:
        must[j]&=must[i]|m[i,j]
        may[j]|=may[i]|m[i,j]
assert must[j]==may[j]==key
print(TIP,len(base),key.bit_count(),flush=True)
for clip,shift in [(True,True),(True,False),(False,True)]:
    try:
        result,stats=curve(base,m,weights,clip=clip,shift=shift)
        print(clip,shift,stats,result,flush=True)
        assert result==expected
    except OverflowError as err:print(clip,shift,'capped',err,flush=True)
