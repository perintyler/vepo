from lifting import recover
from batches import Batches
from guards import prefixes
from git_replay import Index
from source import TIP,paths,target
from pathlib import Path
from ast import literal_eval
import json
root=Path(__file__).parent.parent
expected=literal_eval((root/'296-grove/panel.txt').read_text().splitlines()[-3])
plans=recover(paths)
assert tuple(plans)==expected
print(TIP,len(plans),flush=True)
dense=[p+s for p in sorted({q for p in paths for q in prefixes(p)}) for s in (b'/_spare',b'/_more')]
keys=sorted(paths)
spent=cases=0
catalog=[]
for i,(p,s) in enumerate(plans.items()):
    v=Batches(paths,s,p)
    catalog.append([p,sorted(x.hex() for x in s.first),sorted(x.hex() for x in s.second)])
    for files,good in [([],True),(dense,True),(dense[i%13::23],True),
                        ([keys[i]],False),([keys[i]+b'/x'],False),([dense[2*i%len(dense)].rsplit(b'/',1)[0]],False)]:
        for external in (False,True):
            idx=Index()
            for k in files:idx.change(k,next(iter(target.values())))
            idx.work.clear()
            ok,t=v.validate(idx,external)
            w=sum(t)
            spent+=w
            cases+=1
            assert spent<=2000000
            assert ok==good and w==sum(idx.work.values())
            assert w<=p[0 if external or any(idx.counts[k] for k in s.first) else 1]
            if not files and not external:assert w==p[-1]
print('cases work',cases,spent)
print('named probes',sum(len(s.first)+len(s.second) for s in plans.values()))
print(json.dumps(catalog,separators=(',',':')))
