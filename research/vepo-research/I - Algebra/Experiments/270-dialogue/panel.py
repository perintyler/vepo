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
from dialogue import Dialogue
rng=Random(270)
for mat in (c,transpose(c)):
    l,r=factor(mat)
    protocol=Dialogue([max(l.weight)])
    seen=set()
    def force(side,d):
        return [(d if w==0 else 0 if w==7 else 50)-o for w,o in zip(side.weight,side.offset)]
    for k in range(320):
        if k<64:
            a,b=force(l,k//8),force(r,k%8)
        else:
            a,b=[[rng.randrange(-20,21) for _ in side.offset] for side in (l,r)]
        left,right=l.offer(a),r.offer(b)
        first=protocol.encode([left.signal])
        reply,(j,)=protocol.respond(first,[right])
        i,=protocol.complete([left],reply)
        seen.add(first+reply)
        assert mat[i][j]+a[i]+b[j]==min(val+a[x]+b[y] for x,line in enumerate(mat) for y,val in enumerate(line))
    print(len(mat),protocol.depth,sorted(seen))
    assert len(seen)==protocol.leaves==8
