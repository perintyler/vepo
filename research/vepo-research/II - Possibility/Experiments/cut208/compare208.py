import joint206 as uncut
from cut208 import *
from random import Random
from pathlib import Path
rng=Random(208)
for i in range(80):
    n=rng.randint(2,7)
    rows=tuple(sorted({(rng.randint(1,(1<<n)-1),rng.randrange(2)) for _ in range(rng.randint(1,6))}))
    assert joint(rows)==gain(rows)
print('tiny',W,flush=True)
truth={l.split()[0]:int(l.split()[1])for l in Path(__file__).with_name('first.log').read_text().splitlines()}
for t,p,_ in inputs():
    if t in truth:
        a=lower(p)
        assert a==truth[t],(a,truth[t])
        print(t,a,W,flush=True)
