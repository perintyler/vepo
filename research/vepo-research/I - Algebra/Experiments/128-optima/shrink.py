from pathlib import Path
import json
from verify_prices import history
from prices import check,candidates,quantize
from optima import recover
jobs,edges,_=history()
n=len(jobs)
folder=Path(__file__).parent
for h in (3,4):
    x,q,p=json.loads(Path(f'research/delta-algebra/cert{h}.json').read_text())
    costs=[[abs(i*h//n-k) for k in range(h)] for i in range(n)]
    if h==3:
        for t,f in candidates(costs,edges,x,passes=1024):
            if t<512:continue
            for k in range(6,31):
                q=1<<k
                p=quantize(f,q)
                if check(costs,edges,x,q,p).certified and recover(costs,edges,x,q,p).exact:break
            else:continue
            break
        print(t,q)
        data=json.dumps([x,q,p],separators=(',',':'))+'\n'
        path=folder/'all3.json'
        if path.exists():assert path.read_text()==data
        else:path.write_text(data)
    z=recover(costs,edges,x,q,p)
    print(h,q,z.slack,z.ceiling,z.exact,[(i,d) for i,d in enumerate(z.domains) if len(d)>1],z.pairs)
