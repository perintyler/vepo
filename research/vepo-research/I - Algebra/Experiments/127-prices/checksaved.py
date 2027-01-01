from pathlib import Path
from history import n,pairs
from prices import check
import json
folder=Path(__file__).parent
edges=[(i,j,w) for (i,j),w in pairs.items()]
for h in (3,4):
    x,q,f=json.loads((folder/f'cert{h}.json').read_text())
    costs=[[abs(i*h//n-p) for p in range(h)] for i in range(n)]
    z=check(costs,edges,x,q,f)
    assert z.certified and z.price=={3:134,4:175}[h]
    print(h,z.price,q,z.lower,z.slack,len(edges)*(h-1),len(costs)*h)
    f[len(f)//2][0]+=10**9
    assert not check(costs,edges,x,q,f).certified
    assert not check(costs,edges,[0]*n,q,[[0]*(h-1) for _ in f]).certified
    try:check(costs,edges,x,q,f[1:])
    except ValueError:pass
    else:raise AssertionError
    print('damaged, false winner, truncated rejected')
