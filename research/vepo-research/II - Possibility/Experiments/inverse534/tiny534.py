from inverse534 import *
from order_blocks import Work
from itertools import product
from random import Random
rng=Random(534)
w=Work()
n=0
for _ in range(150):
    stream=[(j*rng.choice([-1,1]),bytes([j])*rng.randint(1,4)) for j in range(1,rng.randint(2,9))]
    stream.insert(rng.randrange(len(stream)),(0,b'\x00'))
    for b in product([False,True],repeat=len(stream)-1):
        model=dict(enumerate(b,1))
        s=b''.join(c for g,c in stream if not g or model[abs(g)]==(g>0))
        assert parse(stream,s,w)==model
        try:parse(stream,s+b'x',w)
        except ValueError:pass
        else:assert False
        n+=1
for stream,s in [([(1,b'a'),(2,b'a')],b'a'), ([(1,b'')],b'')]:
    try:parse(stream,s,w)
    except ValueError:pass
    else:assert False
print(n,dict(w))
