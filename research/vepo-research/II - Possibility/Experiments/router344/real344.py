from router344 import *
from source_ordinal import Atlas
from source import fetch
from visit_route import REFS
from waypoint import Routes
from random import Random
import sys
I,F,full,V,C,L=data()
U,tests=search(V,C,L)
assert not U
T=library(V,L,tests)
masks=mask_table(V,T)
ix=json.loads((Path(__file__).parent.parent/'obligations11'/'sources.json').read_bytes())
atlas=Atlas(*(fetch(ix,sys.argv[1],r)for r in REFS))
routes=Routes(atlas)
rng=Random(338);offset=0;states=[]
for n in atlas.sizes:
    for _ in range(2):states.append(routes.target(offset+rng.randrange(n)))
    offset+=n
pairs=[(routes.target(0),routes.target(10**12)),(set(),V),(set(),routes.adversary),(routes.adversary,V)]
pairs+=list(zip(states[::2],states[1::2]))+list(zip(states[:9],states[11:20]))
for j,(X,Y)in enumerate(pairs):
    w=Work()
    seq=compare(X,Y,C,L,T,masks,w)
    seq.append(routes.between(X,Y))
    def expand(S):return {i for i,k in atlas.rep.items()if k in S}
    D,R=project(expand(X),expand(Y),F,w)
    for P in seq[:-1]:
        if P!=None:verifyroute(D,R,[expand(r)for r in P],full)
    print('pair',j,len(X^Y),files(X^Y,L),[cost(P,L)if P!=None else None for P in seq],w['block'],w['union'],flush=True)
