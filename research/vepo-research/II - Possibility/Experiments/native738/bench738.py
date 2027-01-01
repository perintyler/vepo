from nearest_index import Nearest,Work
from scope719 import cases
from pathlib import Path
import ast
from random import Random
def run(key,args):
    prior=(Path(__file__).parent.parent/'tie736/final.log').read_text()
    ix=Nearest(*args)
    assert 'ok '+str(key)+' '+str((ix.distance,ix.count))+' ' in prior
    seen=set()
    rng=Random(737)
    n=ix.count
    ranks=range(n) if n<=128 else sorted({0,n//2,n-1}|{rng.randrange(n) for _ in range(13)})
    w=Work()
    for k in ranks:
        d,u,v=ix.select(k,w)
        e,a,b=ix.select(k,w,True)
        assert d==e and d not in seen and ix.rank(d,w)==k
        seen.add(d)
    print("ok",key,n,ix.distance,len(seen),dict(ix.work),dict(w))
for key,args in cases():run(key,args)
