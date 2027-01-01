from input import *
from progress import _bits
from channels import Channels
from relays import Relays as Evidence
from delayed import Monotone
from residuals import search
from random import Random
rng=Random(208)
n=len(d)
seqs=(tuple(range(n)),search(d).order)
print(TIP)
for k in (2,4,8,16):
    for teams in (tuple(i*k//n for i in range(n)),tuple(rng.randrange(k) for i in range(n))):
        z=Evidence(d,teams,seqs[0])
        c=Channels(d,teams,seqs[0])
        cost=sum(m.bit_count() for m in z.schedule.values())
        mono=sum(m.bit_count() for m in z.monotone().values())
        assert len(c.triggers)<=cost<=mono<=len(c.changes(seqs[0],False))
        w=Monotone(d,teams,seqs[0])
        result=[]
        robust=[]
        for seq in seqs:
            x=0
            changes=other=0
            for i in seq:
                sent={}
                for r in z.teams:
                    own=x&z.teams[r]
                    sent[r]=[z.message(r,a,x&u) for a,u in z.teams.items() if a!=r]
                    proofs=[w.message(r,a,x&u) for a,u in w.teams.items() if a!=r]
                    for j in _bits(z.teams[r]&~x):
                        assert w.permits(j,own,proofs)==(d[j]&~(x|(1<<j))==0)
                        assert z.permits(j,own,sent[r])==(d[j]&~(x|(1<<j))==0)
                a=teams[i]
                for r in z.teams:
                    if a==r:continue
                    old=x&z.teams[a]
                    other+=w.message(r,a,old)!=w.message(r,a,old|1<<i)
                    changes+=z.message(r,a,old)!=z.message(r,a,old|1<<i)
                x|=1<<i
            result.append(changes)
            robust.append(other)
        assert result[0]==cost and robust[0]==mono
        print(k,len(c.triggers),cost,mono,len(c.changes(seqs[0],False)),result[1],robust[1],sum(bool(q.missing) for v in z.rules.values() for q in v),flush=True)
