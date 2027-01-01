from split import *
from test_synthesis import scalar
from itertools import product
import random
rng=random.Random(4701)
checks=0
for n in range(9):
    for a,b in product(range(1<<n),repeat=2):
        if a&~b: continue
        for m in range(1<<n):
            checks+=1
            if checks<=2000000: continue
            assert checks<=2015539
            assert not token(a,m)&~token(b,m)
print('inclusion',checks,flush=True)
def word(n):
    return [rng.randrange(3) for _ in range(rng.randrange(n+1))]
def emit(q,k):
    return [x for bit,words in q for x in words[bool(bit&k)]]
cnt=Counter()
def score(q,t,k):
    seq=emit(q,k)
    cnt['cells']+=len(seq)*len(t)
    assert cnt['cells']<=5000000
    return scalar(seq,t)
s=Split()
for i in range(200):
    n=i%7+1
    t=word(8)
    q=[]
    for j in range(n):
        q.extend([(0,[word(2)]),(1<<j,[word(3),word(3)])])
    if i<10:
        t=[0]*i
        q=[(b,[[int(i%2)]*len(w) for w in ws]) for b,ws in q]
    parts=s.split(q,t)
    cnt['split']+=len(parts)-1
    for k in range(1<<n):
        cnt['vectors']+=1
        assert cnt['vectors']<=26000
        assert score(q,t,k)==sum(score(qi,ti,k) for qi,ti in parts)
print(cnt,s.work)
