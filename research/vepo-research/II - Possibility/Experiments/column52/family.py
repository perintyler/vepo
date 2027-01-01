from count import *
from pathlib import Path
import json

base=Path(__file__).resolve().parent.parent

def known():
    flags={}
    for folder in ('native50','relative51'):
        d=base/folder
        rows=json.loads((d/'keys.json').read_text())
        labels=json.loads((d/'labels.json').read_text())
        for (n,p,x,h),v in zip(rows,labels,strict=True):
            assert flags.setdefault((n,p,x),(v,h))==(v,h)
    return flags

def permitted(mask,obs,arm):
    endpoints={0,mask}
    if arm=='endpoints': return endpoints
    dirty=any(obs.get(x,0) for x in endpoints)
    if dirty and arm=='largest': return None
    return endpoints|{x for x,v in obs.items() if dirty or not v}

def menu(mask,tuples,work):
    if tuples is None: return []
    assert 0 in tuples and mask in tuples
    reps={}
    rules=[]
    for b in bits(mask):
        key=tuple(bool(b&x) for x in sorted(tuples))
        v=b.bit_length()
        if key in reps:
            u=reps[key]
            rules.extend([(-u,v),(-v,u)])
        else:
            reps[key]=v
    used=list(reps.values())
    work['max_menu']=max(work['max_menu'],len(used))
    work['table']+=1<<len(used)
    assert len(used)<=10 and work['table']<=10000
    allow={sum(int(bool(idx(v)&x))<<j for j,v in enumerate(used)) for x in tuples}
    assert len(allow)==len(tuples)
    for y in range(1<<len(used)):
        if y not in allow:
            rules.append(tuple(sorted(-v if y>>i&1 else v for i,v in enumerate(used))))
    return rules

def compile_menu(n,rules,terms,menus):
    work=Counter()
    f=list(rules)
    for mask,tuples in menus.items(): f.extend(menu(mask,tuples,work))
    rep,dag,members,newrules=reduce(n,f,work)
    newterms=Counter()
    for mask,c in terms.items():
        cols={rep[b.bit_length()] for b in bits(mask)}
        tag=sum(idx(v) for v in cols if not any(v in dag[u] for u in cols))
        newterms[tag]+=c
    newterms={m:v for m,v in newterms.items() if v}
    seq,w=order(members,list(newterms)+list(map(scope,newrules)))
    solver=Solver()
    root=solver.solve(members,newrules,newterms,seq)
    return root,w,work,solver.work
