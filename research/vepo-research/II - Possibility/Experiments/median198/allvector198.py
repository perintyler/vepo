from vector198 import *
from pathlib import Path
import json
truth={}
for l in (Path(__file__).parent.parent/'square194'/'first.log').read_text().splitlines():
    if l.startswith('graph'):
        _,t,_,val=l.split()
        truth[t]=[sum(int(i)*v for i,v in h.items()) for h in json.loads(val)]
for t,p,rr in inputs():
    if t=='021':continue
    try:
        d,h,vals,stats=score(p)
        n,total,k,z,opt,old,new,direct,worst=vals
        assert truth[t]==[total,direct*n]
        W.charge("allapply",d.entries);print(t,vals,stats,'gain',round((min(old,new)-opt)/n,6),flush=True)
    except OverflowError as e:print(t,'cap',e)
print(W)
