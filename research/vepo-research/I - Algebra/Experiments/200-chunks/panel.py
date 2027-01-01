from input import *
from chunks import Recognizer,plan
from residuals import search
from progress import Ideals
from random import Random
n=len(jobs)
z=search(d)
rng=Random(200)
ix=Ideals(d,(1<<n)-1)
samples=[ix.unrank(rng.randrange(ix.size)) for i in range(1000)]
samples.extend([s^(1<<rng.randrange(n)) for s in samples])
samples.extend(rng.getrandbits(n) for _ in range(1000))
ok=[all(not d[i]&~s for i in range(n) if s>>i&1) for s in samples]
print(TIP,len(samples),sum(ok))
for seq in (tuple(range(n)),z.order):
    for linear in (True,False):
        a=Recognizer(d,plan(seq,linear))
        print(linear,a.depth,max(a.sizes),sum(a.sizes[n:]),a.entries,
              sum(item<0 for step in a.steps for item in step.table),flush=True)
        assert [a.accepts(x) for x in samples]==ok
