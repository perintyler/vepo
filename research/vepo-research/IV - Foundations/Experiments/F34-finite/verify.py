from collections import defaultdict
from itertools import combinations_with_replacement
from fractions import Fraction as F
import prefix
# Import replays first stage. Charge both executions conservatively.
prefix.tick("start")
prefix.c["first-run"]=17366
def direct(prefixes):
    d={0:1}
    for group in prefixes:
        e=defaultdict(int)
        for old,count in d.items():
            for i in group:
                prefix.tick("transition")
                e[old|1<<i]+=count
        d=e
    return d
def cover(d,m):
    return sum(count for t,count in d.items() if t&m==m)
def witness(a,early,x,y):
    start=direct([early]*a)
    left,right=[direct([support]*(8-a)) for support in [x,y]]
    return sum(F(w,sum(start.values()))*max(F(cover(s,15^m),sum(s.values()))
              for s in (left,right)) for m,w in start.items())
print("extra split")
a1=prefix.bound(1)
print("witnesses")
for trial in ((6,range(4),(0,1),(2,3)),(1,(0,1),(0,2,3),(1,2,3))):
    print(witness(*trial))
for b in range(8):
    worlds=prefix.seen(8-b)
    for p in combinations_with_replacement(range(1,5),b):
        arm=direct([range(k) for k in p])
        actual=sorted((m.bit_count(),F(cover(arm,m),sum(arm.values()))) for m in worlds)
        assert tuple(v*12**b for _,v in actual)==prefix.score(p,worlds)
print(prefix.c,prefix.c.total())

