from selector578 import endpoints,clean
from retention_proof import *
from order_blocks import Work
from pathlib import Path
import json
w=Work()
p,C,J,x,y,u,v=endpoints()
doc=json.loads(Path(__file__).with_name('retention_proof.json').read_text())
index=Certificate(doc,set(x),C,p.chunks,p.a.total,w)
print('verified',dict(w),index.width)
assert index.reference==x and index.loss==u and index.query(J)[0]==v
for L,T in clean():
    for s,(d,m) in T.items():
        assert index.query([j for i,j in enumerate(L) if s>>i&1])==(u+d,m)
print('matched')
