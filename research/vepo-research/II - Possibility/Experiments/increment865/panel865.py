from increment865 import *
from panel859 import data,inputs,compile_path,Path,json
from routable858 import expand
import gc
E=Path(__file__).parent
if __name__=='__main__':
    prior={(r['key'],r['tag']):r for r in map(json.loads,(E.parent/'origins860/main.log').read_text().splitlines())}
    for (k,t,A,C,H,K,counts,w),(i,u,_,_,raw,steps) in zip(data(),inputs(),strict=True):
        assert (i,u)==(k,t)
        gc.collect()
        d=max(counts);cap=max(map(len,steps))
        n=prior[k,t]['mid']
        r=dict(key=k,tag=t,cap=cap,rank=n//2,discovery=w)
        try:
            selected=at(A,C,H,K,d//2,d-d//2,n//2,r)
            assert r['volume']==n
            groups,rules,weights,_,_=compile_path(A,C,raw,cap,w)
            delta={j for j in A if selected[j]!=A[j]}
            path,split=expand(A,C,raw,groups,rules,weights,cap,delta,w)
            r.update(path=path,split=split,selected=sorted(delta))
        except OverflowError as exc:r['unknown']=str(exc)
        print(json.dumps(r,sort_keys=True),flush=True)
