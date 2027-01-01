from dirty513 import *
rng=Random(513)
for _ in range(350):
    n=rng.randrange(1,7)
    s=(1<<n)-1
    P={j:{rng.randrange(1<<n):rng.randrange(-4,5) for k in range(7)} for j in range(rng.randrange(1,5))}
    old=rng.randrange(1<<n)
    Q={0:(s^old).bit_count(),**{b:1 if b&old else -1 for b in bits(s)}}
    for exempt in (False,True):
        diff,hits=masks(P,s,Q,Work(),exempt)
        obs={}
        for x in range(1<<n):
            if exempt and not live(Q,x):continue
            j=winner(P,x)
            assert obs.setdefault(x&sum(hits),j)==j
        for b in bits(sum(hits)):
            y=hits[b]
            assert obs[y&sum(hits)]!=obs[(y|b)&sum(hits)]
print(350,'canonical and live')
