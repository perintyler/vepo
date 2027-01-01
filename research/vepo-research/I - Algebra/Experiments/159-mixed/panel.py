from guards import *
from git_replay import TIP,snapshot
from mixed import minimum
from realize import realize
from itertools import product
from random import Random
from mixed import _match_groups
rng=Random(159)
colors=[Leaf(1,bytes([i])) for i in range(3)]
attempts=0
for case in range(500):
    # Arbitrary boundary times. Supplies and demands from the same
    # interior release/deadline group need not share actual paths.
    pos={(d,i):2*i+d for i in range(4) for d in (0,1)}
    single=rng.sample(list(pos),rng.randrange(1,6))
    owner={(rng.randrange(2),10+i):rng.randrange(4) for i in range(7)}
    fixed={a:rng.choice(colors+([] if a[0] else [Guard.ANY])) for a in owner}
    count=rng.randrange(1,min(3,len(single))+1)
    free={a:1<<(i if i<count else rng.randrange(count)) for i,a in enumerate(single)}
    groups={a:None for a in free}
    pairs,assignment=_match_groups(fixed,single,groups,free,colors,pos,owner)
    def legal(a,b,v):
        if a in pos and b in pos:return False
        if v[a] is not Guard.ANY and v[a]!=v[b]:return False
        end=pos[a] if a in pos else pos[1,owner[a]]
        begin=pos[b] if b in pos else pos[0,owner[b]]
        return begin<end or begin==end and (a in pos or b in pos)
    assert all(legal(a,b,fixed|assignment) for a,b in pairs)
    assert len(set(e for ab in pairs for e in ab))==2*len(pairs)
    best=0
    for order in product(colors,repeat=count):
        attempts+=1
        v=fixed|{a:order[b.bit_length()-1] for a,b in free.items()}
        choices={0}
        for a in v:
            if not a[0]:
                mask=[1<<i for i,b in enumerate(v) if b[0] and legal(a,b,v)]
                choices|={s|bit for s in choices for bit in mask if not s&bit}
        best=max(best,max(s.bit_count() for s in choices))
    assert best==len(pairs)
print('profiles',case+1,attempts,flush=True)
files=snapshot(TIP)
roots=(b'crates',b'scripts')
items=[p for r in roots for p in sorted(q for q in files if q.startswith(r+b'/'))[:64]]
for variant in range(3):
    ins=[];out=[]
    for i,p in enumerate(items):
        v=files[p]
        a,b=p.split(b'/',1)
        q=[roots[1-roots.index(a)]+b'/'+b,b'scripts/new/'+p,p][variant]
        ins.append((p,(Guard.PRESENT,Guard.ANY,v,Guard.PRESENT)[i%4]))
        if i%4!=3:out.append((q,Original(p) if i%4==0 else v))
    z=Plan(roots,tuple(sorted(ins)),tuple(sorted(out)))
    w=minimum(z)
    for flag in [0,1]:
        t={p:files[p] for p,g in ins if flag or g is not Guard.ANY}
        state=t
        for atom in w.atoms:state=apply(atom,state)
        assert state==apply(z,t)
    print(TIP,variant,len(ins),len(out),len(realize(z)),len(w.atoms),w.orders,w.searches,flush=True)
