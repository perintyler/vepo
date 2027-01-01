from derive348 import *
from pathlib import Path
from source_ordinal import quotient
import json
def records():
    lines=(Path(__file__).parent/'inputs.log').read_text().splitlines()
    assert len(lines)==16
    for j in range(0,16,2):
        a,b,V,C=json.loads(lines[j+1])
        C=tuple(map(tuple,C))
        assert lines[j].startswith(f'pair {a} {b} ')
        rep,R=quotient(set(range(1,len(V)+1)),C,Work())
        L=defaultdict(set)
        for i,p in enumerate(V,1):L[rep[i]].add(p)
        yield a,b,V,C,rep,R,dict(L)
if __name__=='__main__':
    for a,b,V,C,rep,R,L in records():
        lower=max(map(len,L.values()))
        for k in range(lower,9):
            w=Work()
            try:
                T=discover(L,R,w,k)
            except (OverflowError,ValueError)as e:
                print("unknown",a,b,k,str(e),w['read'],flush=True)
                continue
            print('certified',a,b,lower,k,len(T),w,flush=True)
            break
        else:raise AssertionError
