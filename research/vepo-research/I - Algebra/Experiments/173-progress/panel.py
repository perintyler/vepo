from git_replay import TIP,git,changes
from guards import *
from divide import finish,prepare
from collections import Counter
commits=git('rev-list','--reverse','--first-parent',TIP).decode().splitlines()
ops=[[put(p,y,x or Guard.ABSENT) if y else delete(p,x) for p,x,y in changes(i and commits[i-1],c)] for i,c in enumerate(commits)]
jobs=[compile_edits(w) for w in ops]
from progress import Progress,Ideals
from random import Random
rng=Random(173)
for name,edges in [('touch',[]),('serial',[(i,i+1) for i in range(len(jobs)-1)])]:
    p=Progress(jobs,edges)
    code=p.index
    print(TIP,name,len(jobs),len(p.first),code.keep.bit_count(),code.size,(code.size-1).bit_length(),len(code.parts),flush=True)
    try:full=Ideals(code.down,(1<<len(jobs))-1)
    except OverflowError:
        print('full > state cap',flush=True);continue
    print('full',full.size,(full.size-1).bit_length(),len(full.parts),flush=True)
    for i in range(60):
        a=full.unrank(rng.randrange(full.size))
        b=full.unrank(rng.randrange(full.size))
        x,y=p.tag(a),p.tag(b)
        assert code.combine(x,y)==p.tag(a|b) and code.combine(x,y,True)==p.tag(a&b)
        assert p.tag(code.lift(x))==x
        prefix=compile_edits(j for h,j in enumerate(jobs) if a>>h&1)
        assert compose(prefix,p.repair(x))==p.target
    print('verified',name,60,flush=True)
later=[0]*len(jobs)
for i in reversed(range(len(jobs))):
    for j in range(i+1,len(jobs)):
        if set(jobs[i].roots)&set(jobs[j].roots):
            later[i]|=1<<j|later[j]
seen=set();active=0
for i,j in enumerate(jobs):
    if set(j.roots)-seen:active|=1<<i
    seen.update(j.roots)
p=Progress(jobs)
for mask in [active,(1<<len(jobs))-1]:
    states={0:1};peak=0
    for i,up in enumerate(later):
        if not mask>>i&1:continue
        new=Counter()
        for forbidden,n in states.items():
            if not forbidden>>i&1:
                new[forbidden]+=n
            new[(forbidden&~(1<<i))|(up&mask)]+=n
        states=new
        peak=max(peak,len(states))
        assert peak<=50000
    assert states[0]==Ideals(p.index.down,mask).size
    print('forbidden',mask.bit_count(),states[0],peak,flush=True)
for tag in range(p.index.size):
    assert p.tag(p.index.lift(tag))==tag
print('roundtrips',p.index.size)
