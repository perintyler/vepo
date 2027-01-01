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
rng=Random(267)
for src,dst in ((a,b),(b,a)):
    send=[x for p,x in alternatives(src,m)]
    recv=list(alternatives(dst,m))
    print(src.start,dst.start,len(send),len(recv))
    for name,adj in zip(('rational','integer','edge'),conflicts(send,dst,m)):
        labels,proof=protocol(adj)
        assert all(adj[i]>>j&1 for i in proof for j in proof if i!=j)
        assert all(labels[i]!=labels[j] for i,z in enumerate(adj) for j in range(i) if z>>j&1)
        print(name,len(proof),len(set(labels)),labels,proof)
        if name!='edge':continue
        for _ in range(32):
            private={e:rng.randrange(-4,5) for e in sorted(dst.edges)}
            for c in set(labels):
                options=[x for x,l in zip(send,labels) if l==c]
                y=respond(dst,m,options,private)
                for x in options:
                    vals={path:dot(x,v)+sum(private[e] for e in zip(path,path[1:])) for path,v in recv}
                    assert vals[y]==min(vals.values())
