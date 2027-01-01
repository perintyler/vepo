from powers817 import *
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
        m,c,k,s=solution(z,w)
        assert m==r['M'] and c=={int(i):n for i,(v,n) in r['by'].items() if int(i)-v==m}
        out.update(power=k,terms=s,size=len(c))
    except OverflowError as e:out['unknown']=str(e)
    print(json.dumps(out,sort_keys=True))
if __name__=='__main__':
    for (key,args),line in zip(cases(),(E/'../face815/main.log').read_text().splitlines(),strict=True):
        gc.collect()
        trial(key,args,json.loads(line))
