from pathlib import Path
from itertools import product
from random import Random
from switch import _pair,prepare,verify
from reads import Source
from witness import Probe,Rejected
root=Path(__file__).resolve().parent.parent/'F193-three'
steps=0
def spend(n):
    global steps
    assert steps+n<1200000
    steps+=n
for m,file in enumerate(('schedule','opposite')):
    plan={k:v for k,b,v in [line.split() for line in (root/(file+'.txt')).read_text().splitlines()[:-1]]}
    for bits in product((False,True),repeat=8):
        row=[None]*8
        for wave in range(3):
            key=''.join('-' if a is None else str(int(a)) for a in row)
            chosen=_pair(wave,row[:4],row[4:],bool(m))
            assert ''.join('abcdefgh'[j] for j in chosen)==plan[key]
            for j in chosen:row[j]=bits[j]
            spend(len(chosen))
print('verifier probes compared to frozen schedules',steps)
rng=Random(194)
for t in list(range(1,77))+[127,256,513,1023,2048,4095,4096]:
    spend(10*t)
    x=[tuple(bool(rng.getrandbits(1)) for j in range(4)) for i in range(t)]
    truth=tuple(a*b or c*d for a,b,c,d in x)
    p=tuple(tuple(Probe(Source('a'*64,'p.py'),v) for v in row) for row in x)
    read=lambda d,n:dict.fromkeys(n,True)
    worker=prepare(p,read)
    assert len(worker.hint)==(t+1)//2 and sum(map(len,worker.batches))==t
    v=verify(p,worker.hint,read)
    assert v.passed==truth and sum(map(len,v.batches))<=3*t and v.sources==1
    try:q=verify(p,format(rng.getrandbits(len(worker.hint)),f'0{len(worker.hint)}b'),read)
    except Rejected:continue
    assert q.passed==truth and sum(map(len,q.batches))<=3*t
print('units',steps)
