from bounds331 import *
from source_ordinal import Atlas
from visit_route import REFS
from source import fetch
from random import Random
import sys
_,_,_,V,C,L=data()
print('static',required(V,C,L,False,True),required(V,C,L,True,True),flush=True)
print('endpoints',lower(V,V,C,L),lower(set(),V,C,L),flush=True)
ix=json.loads((Path(__file__).parent.parent/'obligations11'/'sources.json').read_bytes())
atlas=Atlas(*(fetch(ix,sys.argv[1],ref)for ref in REFS))
r=Random(331)
points=[(r.randrange(atlas.total),'global') for _ in range(16)]
offset=0
for j,size in enumerate(atlas.sizes):
    points.extend((offset+r.randrange(size),str(j))for _ in range(2))
    offset+=size
for k,label in sorted(points):
    m=atlas.select(k)
    assert atlas.rank(m)==k
    X={i for i in V if m[i]}
    print(label,len(X),lower(X,V,C,L),sha256(str(k).encode()).hexdigest(),flush=True)
print("work",atlas.build,atlas.query)
