from directed import _decode,prepare,verify
from witness import Probe,Rejected
from reads import Source
from random import Random
rng=Random(191191)
choices=[(1<<41)+(j<<37) for j in range(16)]+[0,1,(1<<41)-1]
budget=0
for i in range(2000):
    assert budget+44*3+45+132+132<1500000
    budget+=44*3+45+132+132
    w=choices[i] if i<len(choices) else rng.getrandbits(42)
    hint=f'{w:042b}'
    active,flag=_decode(hint)
    x=[(bool(rng.getrandbits(1)),j in active,bool(rng.getrandbits(1)),bool(rng.getrandbits(1))) for j in range(44)]
    answer=tuple((a and b) or (c and d) for a,b,c,d in x)
    p=tuple(tuple(Probe(Source('f'*64,'one.py'),value) for value in row) for row in x)
    read=lambda d,n:dict.fromkeys(n,True)
    z=verify(p,hint,read)
    assert z.passed==answer and z.sources==1
    a=prepare(p,read)
    assert a.sources==1 and len(a.batches)==1
    assert a.hint==(hint[:-1]+'0' if hint[0]=='0' else hint)
    fake=f'{w^(1<<rng.randrange(42)):042b}'
    try:trial=verify(p,fake,read)
    except Rejected:continue
    assert trial.passed==answer
print('supports',i+1,'units bounded by',budget)
