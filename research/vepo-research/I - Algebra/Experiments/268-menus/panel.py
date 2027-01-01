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
rng=Random(268)
for mat in (c,transpose(c)):
    vs=hull(mat)
    book,clique=codebook(vs)
    print(len(mat),len(mat[0]),len(vs),len(set(book.values())),len(clique),max(spread(x,y) for x in vs for y in vs))
    print([v for v in vs] if len(mat)==25 else tuple(book.values()))
    assert len(clique)==len(set(book.values()))
    assert all(spread(x,y)>=2 for x in clique for y in clique if x!=y)
    for _ in range(256):
        x,y=[[rng.randrange(-5,6) for _ in r] for r in (mat,mat[0])]
        j=reply(book,book[signal(mat,x)],y)
        i=recover(mat,x,j)
        assert x[i]+mat[i][j]+y[j]==min(u+v+mat[r][s] for r,u in enumerate(x) for s,v in enumerate(y))
