from fixed635 import cases
from occurrence_counts import terms
from source_space import Existential
from order_blocks import Work
from fresh662 import trials
from pathlib import Path
import json
def instances():
    for (r,s,old,new),(p,V,B,T,D) in zip(cases(),trials(),strict=True):
        assert (r,s)==p
        w=Work()
        a=Existential(old,new,w)
        K=list(terms(a))
        assert V==a.source|a.gates.keys()
        assert all(tuple(K[j][2:4])==tuple(row) for j,row in D.items())
        yield p,a,K,w
def records():
    for l in Path(__file__).with_name("input.log").read_text().splitlines():
        if l.startswith("chunks "):
            p,K=json.loads(l[7:])
            yield tuple(p),K
if __name__=='__main__':
    for p,a,K,w in instances():
        print('chunks',json.dumps([p,K],separators=(',',':')))
        print('worked',p,len(K),len(a.source),dict(w))
