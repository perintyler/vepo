from scale822 import *
from scope719 import cases
from pathlib import Path
import json,gc
E=Path(__file__).parent
def trial(key,args,r):
    assert json.loads(json.dumps(key))==r['key']
    z=Direct(*args,delay=8 if key in ['double','greedy',((16,0),5)] else 2)
    w=Budget()
    out=dict(key=key,work=w,base=r['face'])
    try:
        for mode in ['syntax','merge','scale']:
            w=Budget()
            m,c=direct(z,w,mode)
            assert m==r['M'] and c=={int(i):n for i,(v,n) in r['by'].items() if int(i)-v==m}
            out[mode]=w
    except OverflowError as e:out['unknown']=str(e)
    print(json.dumps(out,sort_keys=True))
if __name__=='__main__':
    for (key,args),line in zip(cases(),(E/'../face815/main.log').read_text().splitlines(),strict=True):
        gc.collect()
        trial(key,args,json.loads(line))
