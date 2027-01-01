from pathlib import Path
from unittest.mock import patch
import json,subprocess
from histories import Need,plan,verify,collisions
from reads import Source
here=Path(__file__).resolve().parent
head="a8699e821bc3fe3290bf8d9b417f97e9061c3e4bcaf75d4c8e2f10af50a7feed"
r,=json.loads((here/'syntax.json').read_text())['results']
assert len(r['files'])==96 and r['status']=='clean' and r['delta_id']==head
def source(name):
    return Source(head,'research/foundations/'+name+'.py')
pairs=(('histories','calibration'),('histories','witness'),('witness_plan','calibration'),
       ('reads','calibration'),('capacity','signals'),('audit','reads'),
       ('portfolio','visibility'),('witness','calibration'),('reads','allocation'),
       ('witness_plan','histories'),('calibration','audit'),('permutation','portfolio'))
expected=(('plan',),('verify',),('Plan','plan'),('Result','run'),(),('Result',),(),
          ('Result',),(),('plan',),('Result','plan'),())
alts=tuple((source(a),source(b)) for a,b in pairs)*2
W=list((j,i) for j in range(3) for i in range(4))
req=((),)*12+tuple(tuple(i for i,(h,a) in enumerate(W) if a!=b and (h!=g or i<j))
                    for j,(g,b) in enumerate(W))
needs=tuple(Need((i+12,),(i,)) for i in range(12))
raw=subprocess.check_output
calls=[]
def read(cmd):
    assert cmd[:3]==['vepo','read',head] and len(calls)<48
    calls.append(cmd[3])
    payload=raw(cmd)
    assert json.loads(payload)['content'].encode()==Path(cmd[3]).read_bytes()
    return payload
for limit,cost in ((2,None),(3,12),(4,4)):
    h=plan(req,needs,limit)
    if cost is None:
        assert h is None
        print('infeasible',limit)
        continue
    assert verify(req,needs,limit,h)==cost
    pos=len(calls)
    with patch('histories.subprocess.check_output',side_effect=read):
        findings=collisions(req,needs,limit,h,alts)
    assert findings==expected
    assert len(calls[pos:])==len(set(calls[pos:]))==len(set(x for pair in pairs for x in pair))
    print(limit,cost,len(calls)-pos,findings)
    for a in h:print(a)
print('native reads',len(calls))
