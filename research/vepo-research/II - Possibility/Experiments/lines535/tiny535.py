from lines535 import *
from order_blocks import Work
from inverse534 import parse as direct
from itertools import product
from random import Random
rng=Random(535)
w,u=Work(),Work()
count=0
for _ in range(120):
    stream=[(j*rng.choice([-1,1]),b'common\n'*rng.randint(0,5)+bytes([j])+b'\n') for j in range(1,rng.randint(2,9))]
    stream.insert(rng.randrange(len(stream)),(0,b'\x00\n'))
    for x in product([False,True],repeat=len(stream)-1):
        m=dict(enumerate(x,1))
        buf=b''.join(b for g,b in stream if not g or m[abs(g)]==(g>0))
        assert m==parse(stream,buf,w)==direct(stream,buf,u)
        for q in [buf+b'bad\n',buf[:-1]]:
            try:parse(stream,q,w)
            except ValueError:pass
            else:assert False
        count+=1
s=[(1,b'x'),(0,b'y\n')]
try:parse(s,b'xy\n',w)
except ValueError:pass
else:assert False
s=[(i,b'\n'*(1<<(i-1))) for i in range(1,12)]
assert all(parse(s,b'\n'*2047,w).values())
print(count,dict(w),dict(u))
