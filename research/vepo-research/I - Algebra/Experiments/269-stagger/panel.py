import json
from pathlib import Path
from portfolio import parse
from localchoice import dispatch
from crosscost import alternatives,dot
from tolls import conflicts,protocol,respond
from random import Random
folder=Path(__file__).parent.parent/'264-portfolio'
s,p=[json.loads((folder/(x+'.json')).read_text()) for x in ('workflow','program')]
ps,m,w,t=parse(s)
windows=dispatch(s,p,0)
a,b=windows[158,173],windows[239,281]
from menus import codebook,dual,hull,recover,reply,signal,spread,transpose
a,b=windows[158,173],windows[239,281]
c=tuple(tuple(dot(x,y) for _,y in alternatives(b,m)) for _,x in alternatives(a,m))
from stagger import factor
rng=Random(269)
for mat in (c,transpose(c)):
    l,r=factor(mat)
    print(len(mat),l.weight,r.weight,l.size(),r.size())
    found=set()
    for _ in range(1024):
        a,b=[[rng.randint(-9,9)-x for x in side.offset] for side in (l,r)]
        u,v=l.offer(a),r.offer(b)
        found.add((u.signal,v.signal))
        i,j=u.select(v.signal),v.select(u.signal)
        assert mat[i][j]+a[i]+b[j]==min(val+a[x]+b[y] for x,line in enumerate(mat) for y,val in enumerate(line))
    print(len(found))
    def force(side,d):
        return [(d if w==0 else 0 if w==7 else 50)-o for w,o in zip(side.weight,side.offset)]
    for da in range(8):
        for db in range(8):
            a,b=force(l,da),force(r,db)
            u,v=l.offer(a),r.offer(b)
            found.add((u.signal,v.signal))
            i,j=u.select(v.signal),v.select(u.signal)
            assert mat[i][j]+a[i]+b[j]==min(da,db)
    print('augmented',len(found))
    assert len(found)==20
