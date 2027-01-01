from graph213 import allcases
from periodic import Overlay,repeated
from pathlib import Path
import sys,json

def gold():
    N=10**12
    D={}
    for line in (Path(__file__).parent.parent/'repeat235'/'pin.log').read_text().splitlines():
        if line.startswith('graph'):continue
        t,k,_,v,a,b,*_=line.split()
        if a==b:D[t,int(k)]=N*int(v)-int(a)
    for line in (Path(__file__).parent.parent/'seam236'/'main.log').read_text().splitlines():
        if line.startswith('exact'):
            _,t,c,a,v=line.split()
            D[t,100000]=int(v)
    assert len(D)==27
    return D
D=gold()
for t,ids,files in allcases(sys.argv[1:]):
    service=Overlay(*files)
    batches=[service.names(service.witnesses[x])for x in service.bases]if len(service.bases)>1 else [list(service.roots)]
    for fee in [1,1000,100000]:
        r=repeated(service,batches,fee,10**12)
        assert r['cost']==D[t,fee]==r['lower']
        audit=repeated(service,batches,fee,10**12,json.loads(json.dumps(r['receipt'])))
        assert audit['exact'] and audit['cost']==r['cost'] and audit['cuts']==4
        assert sum(sum(len(files[2].get(p,b''))for p in s['overlay'])*part['copies']
                   for part in r['recipes']for s in part['steps'])==r['overlay_bytes']
        print(t,fee,r['cost'],r['overlay_bytes'],r['changes'],len(r['free_blocks']),r['arc_visits'],audit['arc_visits'],flush=True)
    print('total',t,ids,service.parser,service.work,flush=True)
