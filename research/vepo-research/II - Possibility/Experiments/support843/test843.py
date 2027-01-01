from support843 import Trace
from effect_spectrum import Budget
from factored_spectrum import Recipe
from itertools import product
from random import Random
from spectrum_circuit import UNIT
rng=Random(843)
for _ in range(200):
    w=Budget()
    z=Trace([1,2,3],Recipe(w),w)
    groups={}
    for _ in range(20):
        values=[rng.choice([None,0,1,2]) for i in range(8)]
        edges=[(0,0) if v is None else (1,v) for v in values]
        for level in (2,1,0):
            edges=[z.dd.make(level,a,b) for a,b in zip(edges[::2],edges[1::2])]
        n,_=edges[0]
        z.classify({n:UNIT})
        key=tuple(v is not None for v in values)
        assert groups.setdefault(key,z.ids[n])==z.ids[n]
    assert len(groups)==len(set(groups.values()))
print('4000 three-variable functions verified')
