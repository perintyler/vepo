from reads import Source
from witness import Probe,prepare,verify,Rejected
from visibility import syntax
from pathlib import Path
import json
delta="0e32fb7627a509676a8ce8e10098e1386f7f6e6e7bf3a248d7229ccb4a145d4a"
r,=json.loads(Path(__file__).with_name("syntax.json").read_text())["results"]
assert r["status"]=="clean" and r["delta_id"]==delta and len(r["files"])==78
paths=sorted(k["path"] for k in r["files"])
log=[]
def inspect(d,names):
    assert d==delta and len(log)<12
    log.append(names)
    return syntax(d,names)
def panel(disagreements):
    return tuple(tuple(Probe(Source(delta,paths[5*i+j]),(i,j) in disagreements)
                for j in range(5)) for i in range(14))
for bad in (set(),{(0,0),(4,0),(13,0),(11,1),(12,1),(11,4),(12,4)}):
    p=panel(bad)
    worker=prepare(p,inspect)
    checked=verify(p,worker.hint,inspect)
    assert worker.states==checked.states
    assert worker.hint==("00000000011" if bad else "00000000000")
    assert checked.states[11]==checked.states[12]==(0,int(bool(bad)),int(bool(bad)))
    assert tuple(map(len,checked.batches))==(27,16)
    print(checked)
try:
    verify(panel(bad-{(12,1)}),worker.hint,inspect)
except Rejected as e:
    print('rejected',e)
else:
    raise AssertionError
print('file counts',list(map(len,log)))
assert len(log)==12
