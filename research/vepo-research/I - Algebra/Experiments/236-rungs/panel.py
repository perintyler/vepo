from input import *
from rungs import plan,records
from rechain import chain
from residuals import upsets
from flexible import layers
n=len(d)
print(TIP)
def run(d):
    n=len(d)
    p=plan(d)
    assert tuple(records(p.producer,p.consumer))==p.records
    z=chain(list(d)+[x|(x<<n) for x in d],'A'*n+'B'*n,p.producer+tuple(j+n for j in p.consumer))
    assert set(z.foreign)=={(j,j+n) for j in p.records}
    print(n,len(p.records),len(layers(z.order,())),p.records[:12],flush=True)
    return p
p=run(d)
for seq in p.producer,p.consumer:
    acc=Plan()
    for i in seq:
        acc=compose(acc,jobs[i])
        assert acc is not None
    assert acc==h.base.target
up=upsets(d)
nonempty=[i for i in range(n) if d[i]|up[i]!=1<<i]
run([sum(1<<k for k,j in enumerate(nonempty) if d[i]>>j&1) for i in nonempty])
for k in (2,4,16,64):
    one=[(2<<i)-1 for i in range(k)]
    run(one)
    run(one+[x<<k for x in one])
