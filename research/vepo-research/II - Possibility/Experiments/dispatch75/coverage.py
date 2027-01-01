import json,sys
from pathlib import Path
base=Path(__file__).resolve().parent.parent
def load(p):return json.loads(Path(p).read_bytes())
old={}
for d in ('native50','relative51','freeze53','native72'):
    for (n,p,x,h),flag in zip(load(base/d/'keys.json'),load(base/d/'labels.json'),strict=True):
        if n=='021':assert old.setdefault((p,x),(h,flag))==(h,flag)
new=[]
for r in load('keys.json'):
    n,p,x,h=r
    if (p,x) not in old:new.append(r)
    else:assert old[p,x]==(h,0)
print('missing',len(new),[p for n,p,x,h in new])
assert not new
