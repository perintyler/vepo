from tight896 import *
from route_saturation import SaturatedRoute,minimum_total_bound
from route_suffix import SuffixIndex
from route_components import endpoints
from repair_rules import labels
z=next(s for s in map(json.loads,(E.parent/'buffer881/data.log').read_text().splitlines()) if s['key']==48)
w=Budget()

chunks=[(p,tuple(q),n) for p,q,n in z['K']]
obs={i:q for i,(_,q,_) in enumerate(chunks)}
patterns=[labels({i:i in ids for i in z['V']},obs) for ids in z['inputs']]
hard=set(map(tuple,z['F']))
a,c,cap=endpoints(set(z['V']),hard,obs,*patterns,w)
d=sum(a[i]!=c[i] for i in a)
cap=minimum_total_bound(a,c,hard,cap,w)
route=SaturatedRoute(a,c,hard,cap,w)
r=dict(key=48,work=w,peak=cap,distance=d,queries=[])
lo,hi=d//2,(d+1)//2
index=SuffixIndex(a,c,route.rows,chunks,lo,hi,r)

c,e=index.circuits
# Degrees are normalized by each directional price minimum.
width={0:0}
for p in c.live:
    op,x,y,f=c.proofs[p]
    _,u,v,g=e.proofs[p]
    if op=='lit':width[p]=width[x.proof]
    elif op=='mul':
        width[p]=width[x.proof]+width[y.proof]
        w.charge('dense',(width[x.proof]+1)*(width[y.proof]+1))
    else:
        width[p]=max(width[x.proof]+x.shift+u.shift,width[y.proof]+y.shift+v.shift)-f-g
    assert 0<=width[p]<=d
    w.charge('storage',width[p]+1,2000000)
assert width[c.root.proof]+c.root.shift+e.root.shift<=d
print(len(c.live),width[c.root.proof],d,w['dense'],w['storage'])
