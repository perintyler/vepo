from reads import Source
from witness import Probe,prepare,verify,Rejected,length
from random import Random
rng=Random(175)
units=cases=0
def tick(n):
    global units
    units+=n
    assert units<3000000
def inspect(d,names):
    assert 1<=len(names)<=64
    tick(len(names))
    return {s:(int(s[:-3])+int(d[0],16))%3==0 for s in names}
def probe():
    return Probe(Source(rng.choice('af')*64,str(rng.randrange(12000))+'.py'),bool(rng.randrange(2)))
for t in list(range(1,70))+[124,125,126,253,254,509,1021,2045,4093,4096]:
    tick(90*t)
    panel=tuple(tuple(probe() for _ in range(5)) for _ in range(t))
    w=prepare(panel,inspect)
    v=verify(panel,w.hint,inspect)
    assert len(w.hint)==length(t)
    assert v.states==w.states and tuple(map(len,v.batches))==(2*t-1,t+2)
    for _ in range(2):
        if not w.hint:break
        i=rng.randrange(len(w.hint))
        alt=w.hint[:i]+str(int(w.hint[i])^1)+w.hint[i+1:]
        try:verify(panel,alt,inspect)
        except Rejected:pass
        else:raise AssertionError
    cases+=1
print('panels',cases,'units',units)
