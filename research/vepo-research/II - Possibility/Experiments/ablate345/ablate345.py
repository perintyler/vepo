from base345 import *
from source_ordinal import Atlas
from source import fetch
from visit_route import REFS
from waypoint import Routes
from random import Random
import sys,ast
I,F,full,V,C,L=data()
ix=json.loads((Path(__file__).parent.parent/'obligations11'/'sources.json').read_bytes())
atlas=Atlas(*(fetch(ix,sys.argv[1],r)for r in REFS))
routes=Routes(atlas)
rng=Random(338);offset=0;states=[]
for n in atlas.sizes:
    for _ in range(2):states.append(routes.target(offset+rng.randrange(n)))
    offset+=n
pairs=[(routes.target(0),routes.target(10**12)),(set(),V),(set(),routes.adversary),(routes.adversary,V)]
pairs+=list(zip(states[::2],states[1::2]))+list(zip(states[:9],states[11:20]))
log=(Path(__file__).parent.parent/'router344'/'main.log').read_text().splitlines()[-24:]
wins=Counter();totals=Counter()
for j,(X,Y)in enumerate(pairs):
    w=Work()
    D,R=project(X,Y,C,w)
    left=evaluate(D,R,L,w)
    _,index,size,n,measure=log[j].split(' ',4)
    costs,work,union=measure.rsplit(' ',2)
    assert (int(index),int(size),int(n))==(j,len(D),files(D,L))
    right=ast.literal_eval(costs)[1]
    wins['tie'if left==right else 'first' if left<right else 'splice']+=1
    if j>=4:totals.update(dict(first=left[0],splice=right[0],a=left[1],b=right[1],extra=int(work)))
    print(j,left,right,w['graph'],w['union'],int(work),int(union),flush=True)
print("summary",wins,totals,atlas.build)
rng=Random(345)
D,R=project(set(),V,C,Work())
hist=Counter()
for _ in range(32):
    w=Work()
    G=witness(D,R,rng)
    hist[sizes(G,L,w)[0][0]]+=1
print("donor",hist)
