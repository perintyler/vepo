from itertools import product
import sys
print(sys.version)
n=7
paths=[(i,7+i,7+(i+r)%7) for i in range(7) for r in (1,2,4)]
full=(1<<14)-1
best=0
omits={}
work=0
for bits in range(full+1):
    winners=set()
    empty=set()
    for P in paths:
        work+=1
        assert work<1000000
        for x in P:
            if bits>>x&1:
                winners.add(x)
                break
        else:empty.add(P)
    if len(winners)>best:best=len(winners);omits.clear()
    if len(winners)==best:
        for P in empty:omits.setdefault(P,bits)
print(best,len(omits),work)
assert best==9 and len(omits)==21
for key in sorted(omits):print(key,format(omits[key],'014b'))
for i,j in product(range(7),repeat=2):
    if i!=j:
        C=lambda k:{(k+r)%7 for r in (0,1,2,4)}
        assert len(C(i)&C(j))==2
print('all intersections verified')

