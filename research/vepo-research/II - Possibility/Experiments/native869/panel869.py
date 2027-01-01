from route_components import Route, endpoints
from route_address import select
from effect_spectrum import Budget
from repair_rules import labels, valid
from pathlib import Path
import sys,json,gc
E=Path(sys.argv[1])
proof={(r['key'],r['tag']):r for r in map(json.loads,(E.parent/'increment865/main.log').read_text().splitlines())}
for z in map(json.loads,(E.parent/'donors837/data.log').read_text().splitlines()):
    chunks=[(p,tuple(q),n) for p,q,n in z['K']]
    obs={i:q for i,(_,q,_) in enumerate(chunks)}
    patterns=[labels({i:i in ids for i in z['V']},obs) for ids in z['inputs']]
    for layer,tag in [('B','base'),('F','provider')]:
        gc.collect()
        w=Budget()
        prior=proof[z['key'],tag]
        rows=set(map(tuple,z[layer]))
        start,end,peak=endpoints(set(z['V']),rows,obs,*patterns,w)
        d=sum(start[i]!=end[i] for i in start)
        assert peak==prior['cap']
        route=Route(start,end,rows,peak,w)
        out=dict(key=z['key'],tag=tag,work=w)
        mid=select(start,end,route.rows,chunks,d//2,d-d//2,None,out)
        for t in ['rank','volume','active','lo','hi','target']:assert out[t]==prior[t],t
        steps,split=route.expand(mid,w)
        print(json.dumps(dict(out,peak=peak,steps=steps,split=split),sort_keys=True),flush=True)
