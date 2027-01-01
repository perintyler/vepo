from source import *
from stairs import lower,certify
from ast import literal_eval
from pathlib import Path
from ancestral import first_path, arcs
assert all(all(key not in paths for key in prefixes(p)) for p in paths)
idx={x:i for i,x in enumerate(sorted(paths))}
m={e:sum(1<<idx[p] for p,x,y in edits) for e,edits in scripts.items()}
from synclabel import synthesize,forbidden,covers
labels,clique,counts=synthesize(base,m)
print(TIP,counts,len(clique),sum(k.bit_count() for k in labels.values()),flush=True)
print("clique",clique,flush=True)
bad=forbidden(base,m)[0]
from itertools import combinations
assert all(any((a,b) in bad or (b,a) in bad for a in p for b in q) for p,q in combinations(clique,2))
assert set(covers(base,labels)[0])==set(covers(base,m)[0])
assert forbidden(base,labels)[0]==bad
print("labels",list(labels.items()))
from synclabel import graph,color,seek
pairs=sorted(covers(base,m)[0])
adj=graph(pairs,bad)
w,steps=seek(adj,color(adj)[1])
print("seek",steps,w,flush=True)
if w is not None:
    assert len(w)==counts[-1] and all(adj[i]>>j&1 for i,j in combinations(w,2))
    print("optimal", [pairs[i] for i in w])
