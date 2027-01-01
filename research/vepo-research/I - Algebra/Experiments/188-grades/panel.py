from input import *
from forced import capacity
from progress import _bits
m=[h.groups[i].bit_count() for i in F]
d=[sum(1<<j for j,y in enumerate(F) if h.base.index.down[x]>>y&1) for x in F]
c=capacity(m,d)
from grades import Grades
from random import Random
rng=Random(188)
seed=sum(1<<i for j,k in zip(F,c.plans[20][1]) for i in list(_bits(h.groups[j]))[:k])
from path import chain
order=list(chain(h,F,m,d,c))+list(reversed(list(_bits(h.full^seed))))
sizes=[0,6,20,32,64,128,256,432]
sets=[sum(1<<i for i in order[:s]) for s in sizes]
g=Grades(h,sets,[(i,i+1) for i in range(len(sets)-1)])
print(TIP,flush=True)
for s,sel,q in zip(sizes,sets,g.codes):
    independent=h.codec(sel).index.size
    print(s,(independent-1).bit_length(),(q.index.size-1).bit_length(),q.index.size,flush=True)
bycut=[]
for t in range(16):
    x=rng.getrandbits(len(h.files))<<len(jobs)
    for i in rng.sample(range(len(jobs)),rng.randint(0,15)):x|=h.down[i]
    J=x&((1<<len(jobs))-1);C=x>>len(jobs)
    prefix=compile_edits([Plan((h.files[i],),(),()) for i in _bits(C)]+[jobs[i] for i in _bits(J)])
    labels=[z.label(C,J) for z in g.codes]
    for i,a in enumerate(labels):
        assert g.convert(len(sets)-1,i,labels[-1])==a
        assert compose(prefix,g.codes[i].repair(a))==h.base.target
    bycut.append(labels)
for a,b in zip(bycut,bycut[1:]):
    both=g.codes[-1].index.combine(a[-1],b[-1])
    for i,z in enumerate(g.codes):
        assert g.convert(len(g.codes)-1,i,both)==z.index.combine(a[i],b[i])
