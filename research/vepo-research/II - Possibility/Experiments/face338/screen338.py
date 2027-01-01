from face338 import *
from source_ordinal import Atlas
from source import fetch
from visit_route import REFS
from random import Random
import sys
_,_,_,V,C,L=data()
ix=json.loads((Path(__file__).parent.parent/'obligations11'/'sources.json').read_bytes())
atlas=Atlas(*(fetch(ix,sys.argv[1],r)for r in REFS))
rng=Random(338);offset=0;states=[set(),V]
for n in atlas.sizes:
    for _ in range(2):
        k=offset+rng.randrange(n);m=atlas.select(k)
        states.append({i for i in V if m[i]})
    offset+=n
w=Work();hist=Counter();peak=0
for i,X in enumerate(states):
    for j,Y in enumerate(states):
        if i==j:continue
        a,b,d=bounds(X,Y,C,L,w)
        hist[a,b]+=1
        if a>peak:
            print("improve",i,j,a,b,d);peak=a
print("hist",hist,w,atlas.build,atlas.query)
