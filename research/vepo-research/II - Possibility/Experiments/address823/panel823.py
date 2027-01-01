from address823 import *
from scope719 import cases
from effect_prices import witness
from effect_spectrum import EffectSpectrum
from pathlib import Path
import json,gc
E=Path(__file__).parent
def trial(key,args,r):
    assert json.loads(json.dumps(key))==r['key']
    delay=8 if key in ['double','greedy',((16,0),5)] else 2
    w=Budget();s=Budget()
    out=dict(key=key,solve=w,select=s,checked=0,answers=[])
    try:
        q=Optima(Direct(*args,delay=delay),w)
        assert q.layers=={int(i):tuple(v) for i,v in r['by'].items()}
        out['n']=len(q.layers)
        results=[]
        for d in sorted(set([min(q.layers),r['d'],max(q.layers)])):
            val,n=q.layers[d]
            seen=set()
            for rank in sorted({0,n-1}):
                changes=q.select(d,rank,s)
                assert changes not in seen and len(changes)==val
                seen.add(changes)
                results.append((d,rank,changes))
        del q
        gc.collect()
        if key in ('double','greedy'):
            for d,rank,changes in results:
                if d!=r['d']:continue
                bill,old,new,ctrl=witness(*args,changes,d)
                assert sum(old[i]!=new[i] for i in old)==d
                out['answers'].append(dict(bill=bill,rank=rank,xor=sorted(changes),ctrl=ctrl))
        old=EffectSpectrum(*args,delay=delay)
        check=Budget()
        for d,rank,changes in results:
            od,rr=old.address(changes,check)
            assert od==d and old.select(od,rr,check)==changes
            out['checked']+=1
        out['old']=check
    except OverflowError as e:out['unknown']=str(e)
    print(json.dumps(out,sort_keys=True))
if __name__=='__main__':
    for (key,args),line in zip(cases(),(E/'../face815/main.log').read_text().splitlines(),strict=True):
        gc.collect()
        trial(key,args,json.loads(line))
