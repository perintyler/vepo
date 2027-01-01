from pathlib import Path
from history import n,pairs
from projection import project,bound
edges=[(i,j,w) for (i,j),w in pairs.items()]
for h,s in enumerate(Path(__file__).with_name("witness.txt").read_text().splitlines(),3):
    x=list(map(int,s))
    rows=[[abs(i*h//n-p) for p in range(h)] for i in range(n)]
    for omega in [1.,1.5,1.9]:
        print(h,omega,[(k,round(bound(rows,edges,f),4)) for k,f in project(rows,edges,x,omega,500)],flush=True)
