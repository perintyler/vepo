from distance_layers import DistanceLayers
from nearest_index import Nearest
from order_blocks import Work
from scope719 import cases
from pathlib import Path
from random import Random
from live725 import memory
import gc

def trial(key,args):
    gc.collect()
    memory()
    ix=DistanceLayers(*args)
    prior=Path(__file__).parent.parent/'unrank754/scope.log'
    assert "ok "+str(key)+" "+str(ix.counts)+" " in prior.read_text()
    nearest=Nearest(*args)
    assert (nearest.distance,nearest.count)==(ix.minimum,ix.counts[0])
    rng=Random(754)
    w=Work()
    seen=set()
    for g,n in enumerate(ix.counts):
        for k in sorted({0,n//2,n-1}|{rng.randrange(n) for _ in range(3)}) if n else []:
            d,u,v=ix.select(g,k,w)
            alt,r,s=ix.select(g,k,w,True)
            assert d==alt and d not in seen and ix.rank(g,d,w)==k
            if g==0:assert nearest.select(nearest.rank(d,w),w)[0]==d
            seen.add(d)
    print('ok',key,ix.counts,len(seen),ix.work['nodes'],dict(w))
for key,args in cases():trial(key,args)
