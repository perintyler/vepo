"""Check actual prefix12 counters against the law. Digest columns are a modeled strong alternative."""
from pathlib import Path
from balance import paths,check,direct
import re
raw=(Path(__file__).resolve().parent.parent/'prefix12/remote.log').read_text()
for name,L in [('identifier',1094),('recover',1106),('alternating',1095),('early',1084)]:
    s=next(x for x in raw.splitlines() if 'prefix-replay '+name+' ' in x)
    a,b=s.split(' direct=')
    b=b.split(' index=')[1].split(' warm=')[0]
    def value(x,k):return int(re.search(r'\b'+k+r': (\d+)',x)[1])
    P,R=value(a,'probes'),value(a,'retained_probes')
    U,B=value(b,'probes'),value(b,'tested_literals')
    n=64
    assert P+U+B==(n-1)*(L+1)
    assert P+U==(n-1)*L-(63-6)
    assert value(a,'freeze_bytes')==n*L
    print(name,'P R U B',P,R,U,B,'sum P+U+B',P+U+B,'full',L*(n-1),'digest input either',n*L)
for unique in [1,2,4,8,16,32,64]:
    rows=[f'{i%unique:06b}'+'x'*58 for i in range(64)]
    P,R,H,B,U,lo,hi=check(rows)
    print('distinct',unique,'radix P R B U digest',P,R,B,U,unique*64,
          'direct fresh retained mask digest',(64-unique)*64,(64-unique)*64,(unique-1)*64,4096)
# Warm index, repeated arrivals, partial retention, arbitrary demand and one certificate.
def warm(old,stream,keep,ask):
    T0,T=paths(old),paths(old+stream)
    C=paths(keep)
    W=paths(ask)
    L=len(old[0]);f=len(set(stream)-set(old))
    P=direct(old+stream)[1]-direct(old)[1]
    assert C<=T0 and W<=T
    V=len(W-C)
    rhs=f*(L+1)+(len(stream)-f)*L+len((W&T0)-C)-len((T-T0)-W)
    assert P+V==rhs
    print("warm","P V",P,V,"excess",len((W&T0)-C),"deficit",len((T-T0)-W))
prior=['000','010','111'];stream=['001','011','000','001']
warm(prior,stream,prior,stream)
warm(prior,stream,prior[:1],prior+stream)
warm(prior,stream,prior,['000'])
# A transaction cancelled after the first path can compare without publishing.
a=['000'];b=['001']
aborted=direct(a+b)[1]-direct(a)[1]
assert aborted==3 and direct(a+b)[1]==3
print('abandoned/retry P',aborted+direct(a+b)[1],'committed P',direct(a+b)[1])
