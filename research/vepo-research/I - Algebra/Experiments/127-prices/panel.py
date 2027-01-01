from history import n,pairs
from prices import candidates,check,quantize
from pathlib import Path
import json
folder=Path(__file__).parent
edges=[(i,j,w) for (i,j),w in pairs.items()]
for h,s in enumerate((folder/'witness.txt').read_text().splitlines(),3):
    x=list(map(int,s))
    rows=[[abs(i*h//n-p) for p in range(h)] for i in range(n)]
    for t,table in candidates(rows,edges,x):
        for p in range(25):
            scale=1<<p
            f=quantize(table,scale)
            r=check(rows,edges,x,scale,f)
            if r.certified:break
        print(h,t,scale,r.lower,r.slack,r.certified,sum(v>r.slack for row in r.unary for v in row))
    assert r.certified
    data=json.dumps([x,scale,f],separators=(',',':'))+'\n'
    print('certificate',h,len(data),max(abs(v) for row in f for v in row))
    saved=folder/f'cert{h}.json'
    if saved.exists():
        assert saved.read_text()==data
    else:saved.write_text(data)
