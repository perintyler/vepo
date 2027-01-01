from face815 import *
from scope719 import cases
from pathlib import Path
import json,gc
E=Path(__file__).parent
def rows(file):
    return [json.loads(l) for l in (E.parent/file).read_text().splitlines()]
def trial(key,args,ref):
    assert ref['name']==json.loads(json.dumps(key))
    z=FactoredSpectrum(*args,delay=8 if key in ['double','greedy',((16,0),5)] else 2)
    d=ref['d']
    fw=Budget();bw=Budget()
    out=dict(key=key,d=d,full=bw,face=fw)
    try:
        M,counts=face(z,fw)
        data=full(z,bw)
        assert data.keys()==z.counts.keys()
        for i,(k,n) in data.items():
            assert 0<n<=z.counts[i]
        assert M==max(i-k for i,(k,n) in data.items())
        assert counts=={i:n for i,(k,n) in data.items() if i-k==M}
        for r in rows('unit814/main.log'):
            if r['key']==ref['name']:assert data[d]==(r['k'],r['n'])
        out.update(M=M,hit=d in counts,coverage=len(counts),size=len(data),first=min(counts),last=max(counts),
                   holes=sum(min(counts)<=i<=max(counts) and i not in counts for i in data),
                   by=data,mode=data[d])
    except OverflowError as e:out['unknown']=str(e)
    print(json.dumps(out,sort_keys=True))
if __name__=='__main__':
    for (key,args),r in zip(cases(),rows('native802/sweep.log'),strict=True):
        gc.collect()
        trial(key,args,r)
