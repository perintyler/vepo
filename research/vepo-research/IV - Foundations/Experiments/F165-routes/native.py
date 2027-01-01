from routes import Stage,Choice,inspect_tree
from visibility import syntax
from reads import Source
import json
from pathlib import Path
delta="7f9aaf7aa856df152396b632665f0168e6460c5502efb3f738a980afb74d8737"
r,=json.loads(Path(__file__).with_name("syntax.json").read_text())['results']
assert r["status"]=="clean" and r["delta_id"]==delta and len(r["files"])==76
files=iter(sorted(d["path"] for d in r["files"]))
stages=(Stage(-1,8),Stage(0,2),Stage(1,7),Stage(2,2),Stage(2,2))
menus=tuple(tuple(Choice(Source(delta,next(files)),y,(y+1)%s.outputs) for y in ys)
            for s,ys in zip(stages,((7,), (0,)*7+(1,), (2,6), (0,1,0,0,1,0,1), (1,1,0,0,0,0,0))))
log=[]
def observe(d,names):
    assert len(log)<7 and d==delta
    log.append(names)
    return syntax(d,names)
out=inspect_tree(stages,menus,2,8,observe)
assert len(log)==2 and tuple(map(len,log))==(3,5)
serial=[]
for i,s in enumerate(stages):
    a=menus[i][serial[s.parent] if i else 0]
    bit=observe(delta,(a.source.path,))[a.source.path]
    serial.append(a.faulty if bit else a.clean)
assert out.states==tuple(serial)==(7,1,6,1,0)
print(out)
print(log)
