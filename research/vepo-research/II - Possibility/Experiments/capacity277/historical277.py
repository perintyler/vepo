from transaction_spectrum import spectrum
from fixed273 import fetch
from pathlib import Path
import json,sys,ast
root=Path(__file__).parent.parent
hist=(root/'midpoint174'/'history.txt').read_text().splitlines()
data={};groups=[]
for a,folder in zip(['transfer139','midpoint174','history118'],sys.argv[1:],strict=True):
    ix=json.loads((root/a/'sources.json').read_bytes())
    groups.append(set(ix))
    for ref in ix:data[ref]=fetch(ix,folder,ref)
for label,G in zip('ABCD',[*groups[:2],groups[0]|groups[1],groups[2]]):
    refs=sorted(G,key=hist.index,reverse=True)
    result=spectrum([data[r]for r in refs])
    expected=ast.literal_eval((root/'project275'/'main.log').read_text().split('result '+label+' ')[1].splitlines()[0])
    assert result["histogram"]==expected
    print(json.dumps(dict(refs=refs,**result),sort_keys=True),flush=True)
