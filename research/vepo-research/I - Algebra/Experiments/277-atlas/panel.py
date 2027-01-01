from itertools import product
from pathlib import Path
import json
from atlas import build
from copy import deepcopy
from math import prod
d=Path(__file__).parent.parent
s=json.loads((d/'264-portfolio/workflow.json').read_text())
rows,select=build(s)
assert len(rows)==13 and sum(r['routes'] for r in rows)==19620
print(json.dumps(rows,separators=(',',':')))
assert build(s,rows)[0]==rows
seen=set()
for i,r in enumerate(rows):
    choices=[range(n) for _,_,n in r['choices']]
    assert prod(map(len,choices))==r['routes']
    for v in product(*choices):
        x=tuple(select(i,v))
        assert x not in seen and len(seen)<25000
        seen.add(x)
    print(i,len(choices),r['routes'])
for mode in range(4):
    bad=deepcopy(rows)
    if mode==0:bad.pop()
    if mode==1:bad[2]['cost'][1]-=1
    if mode==2:bad[3]['routes']+=1
    if mode==3:bad[1]['choices'].pop()
    try:build(s,bad)
    except ValueError as e:print(str(e))
    else:raise AssertionError
