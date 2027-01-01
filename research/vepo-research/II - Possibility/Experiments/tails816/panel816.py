from tails816 import *
from pathlib import Path
from scope719 import cases
import json,gc
E=Path(__file__).parent
def trial(key,args,r):
    assert json.loads(json.dumps(key))==r['key']
    z=FactoredSpectrum(*args,delay=8 if key in ['double','greedy',((16,0),5)] else 2)
    ref={int(i):tuple(v) for i,v in r['by'].items()}
    for B in ([1,2] if key in ['double','greedy',((96,80),5)] else [1]):
        w=Budget()
        out=dict(key=key,B=B,n=len(ref),work=w,base=r['full'])
        try:
            assert layers(z,w,1,B)==ref
            if B==1:assert w['pairs']==r['face'].get('pairs',0)
        except OverflowError as e:out['unknown']=str(e)
        print(json.dumps(out,sort_keys=True))
if __name__=='__main__':
    for (key,args),line in zip(cases(),(E/'../face815/main.log').read_text().splitlines(),strict=True):
        gc.collect()
        trial(key,args,json.loads(line))
