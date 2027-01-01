from progress import _bits
from input import *
from attached import choose
from random import Random
rng=Random(186)
print(TIP,len(jobs),len(h.files),len(F),h.base.index.size,sum(j+1 for j in h.owner))
for values in ([1]*len(h.files),[i+1 for i in h.owner]):
    (gain,chosen),vis=choose(h,values,8192)
    z=h.codec(chosen)
    print(gain,vis,z.index.size,[h.owner[i] for i in _bits(chosen)],flush=True)
    miss=0
    for t in range(250):
        tag=z.label(h.full,(1<<t)-1)
        k=z.bypass(tag)
        miss+=len(h.files)-k.bit_count()
        assert k==chosen|sum(h.groups[:t])
        if t in (0,3,5,15,133,249):
            checks=[Plan((x,),(),()) for x in h.files]
            assert compose(compile_edits(checks+jobs[:t]),z.repair(tag))==h.base.target
    print('remaining',miss)
    for _ in range(20):
        pair=[]
        for j in range(2):
            full=rng.getrandbits(len(h.files))<<len(jobs)
            for i in rng.sample(range(len(jobs)),rng.randint(0,8)):full|=h.down[i]
            I=full&((1<<len(jobs))-1);C=full>>len(jobs)
            tag=z.label(C,I)
            prefix=[Plan((h.files[i],),(),()) for i in _bits(C)]+[jobs[i] for i in _bits(I)]
            assert compose(compile_edits(prefix),z.repair(tag))==h.base.target
            pair.append((C,I,tag))
        (C,I,x),(D,J,y)=pair
        assert z.index.combine(x,y)==z.label(C|D,I|J)
