from collections import Counter
from pathlib import Path
import json
for tag in ['group','all']:
    ours,direct=Counter(),Counter()
    total=0
    for l in Path(__file__).with_name('main.log').read_text().splitlines():
        assert l.startswith('case ')
        p,j,label,n,size,lengths,one,many=json.loads(l[5:])
        if label!=tag:continue
        ours.update(one)
        direct.update(many)
        total+=size
    print(tag,total,dict(ours))
    print('direct',dict(direct))
from archive704 import Archive,evaluate
from attached_rules import TRUE
x={1:False,2:False}
ix=Archive(x,set(),{(1,2)}, {},[(i,(i,TRUE),1) for i in x],set(),set(x))
eff=ix.effects()
assert [len(evaluate(eff,i,ix.work)) for i in range(4)]==[2,1,1,2]
print('ties',sorted(eff))
