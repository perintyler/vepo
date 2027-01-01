from branch469 import proof
from verify469 import verify,Work,bits
from random import Random
r=Random(469)
L=Work()
for _ in range(200):
    w=[r.randint(1,8) for _ in range(7)]
    W={1<<i:a for i,a in enumerate(w)}
    rows={r.randrange(1,128) for _ in range(12)}
    opt=min(sum(W[i] for i in bits(v)) for v in range(128) if all(v&x for x in rows))
    for d in [0,1]:
        p=proof({x:x for x in rows},W,opt+d,L)
        if d:assert p is None
        else:verify(p,w,opt,lambda x:x,L)
for p in [[[3,1],[5,1]], [0,[[3,1]],[[3,1],[5,1]]], [0,[],[]],[[1,-1],[3,3]]]:
    try:verify(p,[1]*3,2,lambda x:x,L)
    except ValueError:continue
    raise AssertionError
print(200,dict(L))
