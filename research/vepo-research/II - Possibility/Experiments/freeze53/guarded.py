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
    assert tuples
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
    assert len(used)<=10 and work['table']<=15000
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
def reduce(n,rules,work):
    adj={i:set() for i in range(1,n+1)}
    for c in rules:
        if len(c)==2 and min(c)<0<max(c): adj[-min(c)].add(max(c))
    reach={}
    for v in adj:
        s={v}
        q=[v]
        while q:
            u=q.pop()
            work['visits']+=len(adj[u])
            assert work['visits']<=7000000
            for w in adj[u]:
                if w not in s:
                    s.add(w)
                    q.append(w)
        reach[v]=s
    rep={v:min(w for w in reach[v] if v in reach[w]) for v in adj}
    members=defaultdict(int)
    for v,r in rep.items(): members[idx(r)]|=idx(v)
    dag={r:{rep[v] for v in reach[r]}-{r} for r in set(rep.values())}
    reduced=set()
    for v,s in dag.items():
        cover=s-set().union(*(dag[w] for w in s))
        reduced.update((-v,w) for w in cover)
    for c in rules:
        if len(c)==2 and min(c)<0<max(c): continue
        if any(v in reach[-u] for u in c if u<0 for v in c if v>0): continue
        reduced.add(tuple(sorted({rep[abs(v)]*(1 if v>0 else -1) for v in c})))
    work.update(dict(reps=len(members),rules=len(reduced)))
    return rep,dag,dict(members),sorted(reduced)

