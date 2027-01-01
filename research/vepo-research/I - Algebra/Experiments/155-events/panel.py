from guards import Plan,apply,compile_edits
from git_replay import TIP,snapshot
from events import minimum
files=snapshot(TIP)
roots=(b'crates',b'scripts')
old={p:files[p] for r in roots for p in sorted(q for q in files if q.startswith(r+b'/'))[:64]}
for mode in (0,1):
    new={}
    for p,v in old.items():
        a,b=p.split(b'/',1)
        q=(roots[1-roots.index(a)]+b'/'+b) if mode==0 else b'scripts/new/'+p
        assert q not in new
        new[q]=v
    plan=Plan(roots,tuple(sorted(old.items())),tuple(sorted(new.items())))
    z=minimum(plan,next(iter(old.values())))
    assert compile_edits(z.atoms)==plan
    t=old.copy()
    for atom in z.atoms:
        t=apply(atom,t)
    assert t==new
    print(TIP,mode,len(old),[sum(p.startswith(r+b'/') for p in old) for r in roots],z.events,len(z.atoms),z.orders,z.matchings,sum(len(a.updates()) for a in z.atoms))
