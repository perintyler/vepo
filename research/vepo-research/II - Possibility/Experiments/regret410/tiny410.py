from regret410 import *
from random import Random

def verify(n,t):
    z,b,m,q,g=summary(n,t)
    scores=[sum(a[x&s] for s,a in t) for x in range(1<<n)]
    assert (z,b,m,g,scores[q])==(scores.count(0),max(scores),scores.count(max(scores)),sum(scores),max(scores))

r=Random(410)
for n in range(1,12):
    t=[]
    for _ in range(9):
        s=r.randrange(1<<n)
        t.append((s,{x:r.randrange(3) for x in rows(s)}))
    verify(n,t)
for t in measures(["a","b"],{b"a/b":1,b"a":2,b"b/a/b":1,b"//":1}):
    verify(9,t)
verify(3,[(2,{0:0,2:1}),(2,{0:1,2:0})])
print("passed")
