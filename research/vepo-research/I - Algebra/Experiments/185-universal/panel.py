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
from universal import Frontier
sizes=[g.bit_count() for g in z.groups]
times=[weights[i] for i in result.leaders]
f=Frontier(sizes,times)
print('frontier',len(f.counts),f.steps,f.peak,flush=True)
prev=10**9
values=[]
for b in range(133,433):
    v=f.at(1<<b)
    assert v.work<=prev
    prev=v.work
    values.append(v.work)
    if b in (133,134,144,160,192,256,432):
        print(b,v.work,v.gain,flush=True)
        p=v.encode(z.groups)
        for t in (0,1,70,249):
            done=sum(1<<i for i,x in enumerate(weights) if x<=t)
            k=p.bypass(p.label(full,done))
            assert n-k.bit_count()==sum(r for r,t0 in zip(v.residuals,times) if t0>t)
            prefix=compile_edits([Plan((x,),(),()) for x in files]+[y for job in ops[:t] for y in job])
            assert compose(prefix,continuation(target,{files[i] for i in _bits(k)}))==target
print('bits',*values)
for goal in (20000,10000,1000,100,1,0):
    v=f.at(next(c for c in f.counts if f.table[c][0]<=goal))
    print('target',goal,(v.labels-1).bit_length(),v.work)
