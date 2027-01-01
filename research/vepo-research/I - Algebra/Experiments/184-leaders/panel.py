from input import *
from leaders import design
from persistent import optimize
from progress import _bits
from library import continuation
from math import prod
result=design(rows,anchors,weights)
print(TIP,n,largest,result.unconstrained,result.lower)
z=result.blocks
if z is None:print('abstain');quit()
print(z.cost,score(z.groups),score(layered(rows,anchors).groups))
print(*z.groups)
w=[0]*n
for g in z.groups:
    for i in _bits(g):w[i]=min(weights[j] for j in _bits(g))
full=(1<<n)-1
for b in (133,134,144,160,192,256,432):
    p=optimize(z.groups,w,1<<b)
    loss=0
    for t in range(len(ops)+1):
        done=sum(1<<i for i,x in enumerate(weights) if x<=t)
        k=p.bypass(p.label(full,done))
        loss+=n-k.bit_count()
        if t in (0,1,5,77,133,234,249):
            prefix=compile_edits([Plan((x,),(),()) for x in files]+[y for job in ops[:t] for y in job])
            assert compose(prefix,continuation(target,{files[i] for i in _bits(k)}))==target
    assert loss==result.lower-p.gain
    print(b,p.keep.bit_count(),loss,flush=True)
