from verify_prices import history
from prices import candidates,quantize,check
from optima import recover
import json
from pathlib import Path
from collections import Counter
from math import prod
jobs,edges,_=history()
n=len(jobs)
for h in (3,4):
    x,q,p=json.loads(Path(f'research/delta-algebra/cert{h}.json').read_text())
    costs=[[abs(i*h//n-k) for k in range(h)] for i in range(n)]
    def run(t,q,p):
        z=check(costs,edges,x,q,p)
        if not z.certified:return
        r=recover(costs,edges,x,q,p)
        print(h,t,q,r.slack,r.ceiling,r.exact,Counter(map(len,r.domains)),len(r.pairs),prod(map(len,r.domains)),flush=True)
        if r.exact and not (path:=Path(__file__).with_name(f'precise{h}.json')).exists():
            path.write_text(json.dumps([x,q,p],separators=(',',':'))+'\n')
    run(0,q,p)
    q=1<<30
    for t,f in candidates(costs,edges,x,passes=2048):
        run(t,q,quantize(f,q))
