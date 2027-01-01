from mismatch820 import *
from pathlib import Path
import json,gc
from scope719 import cases
E=Path(__file__).parent
def check(key,args,r):
    assert r['key']==json.loads(json.dumps(key))
    z=Direct(*args,delay=8 if key in ['double','greedy',((16,0),5)] else 2)
    w=Budget()
    out=dict(key=key,work=w)
    try:
        s,n,pairs=solve(z,w)
        assert n==r['mass'] and s==r['M']
        free=sorted(j for j,v in pairs.items() if v==n)
        assert set(r['low'])<=set(free)<=set(r['upper'])
        out.update(low=len(r['low']),high=len(r['upper']),free=free,partial={j:v for j,v in pairs.items() if 0<v<n},mass=n,power=r['power'])
    except OverflowError as e:out['unknown']=str(e)
    print(json.dumps(out,sort_keys=True))
if __name__=='__main__':
    for (key,args),line in zip(cases(),(E/'../free818/main.log').read_text().splitlines(),strict=True):
        gc.collect()
        check(key,args,json.loads(line))
