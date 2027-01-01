from functools import partial
from watch import Watch
from localplan import Team
from fractions import Fraction
from input import *
from localplan import network,design
from random import Random
from unseen import certify
from consider import insert
from flexible import layers
rng=Random(208)
n=len(d)
print(TIP)
total=0
for k in (2,4,8,16):
    for teams in (tuple(i*k//n for i in range(n)),tuple(rng.randrange(k) for i in range(n))):
        assert certify(d,teams,range(n)) is not None
        p,edges=design(d,teams,range(n))
        q=insert(tuple(d),edges)
        actors=network(d,teams,range(n),edges,partial(Watch,rng=Random(230)))
        checks=idle=sent=overtaken=delivered=0
        ready=set()
        def refresh(a):
            global checks,idle
            actor=actors[a]
            for j in actor.blocks:
                if actor.sender.done>>j&1:continue
                checks+=1
                assert actor.ready(j)==Team.ready(actor,j)
                if actor.ready(j):ready.add(j)
                else:idle+=1
        for a in actors:refresh(a)
        queue=[]
        seq=[]
        prefix=0
        acc=Plan()
        r=Random(229)
        while queue or ready:
            if ready and (not queue or r.randrange(4)):
                j=r.choice(sorted(ready))
                ready.remove(j)
                prefix|=1<<j
                assert not q[j]&~prefix
                acc=compose(acc,jobs[j])
                assert acc is not None
                seq.append(j)
                a=teams[j]
                for m in actors[a].complete(j).items():
                    sent+=1
                    queue.extend([m,m])
            else:
                ch,mask=queue.pop()
                a=ch[1]
                overtaken+=bool(mask&~actors[a].veto[ch])
                actors[a].receive(ch,mask)
                delivered+=1
            refresh(a)
        assert len(seq)==n and acc==h.base.target and sent==p
        total+=checks+delivered+n
        assert total<=1000000
        inc=sum(a.incidences for a in actors.values())
        assert inc==sum(a.inspected for a in actors.values())
        harm=sum((Fraction(1,i+1) for a in actors.values() for j,m in a.blocks.items()
                  for i in range(m.bit_count()+len(a.inbox[j]))),Fraction(0))
        print('watch',k,p,inc,sum(a.wakes for a in actors.values()),round(float(harm),3),flush=True)
        print(k,p,len(edges),len(layers(q,())),sent,delivered,overtaken,checks,idle,sum(a.sender.visits for a in actors.values()),flush=True)
print(total)
