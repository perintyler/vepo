from projection740 import *
from nearest_index import Nearest
from scope719 import cases
from collections import Counter,defaultdict
from itertools import product
from pathlib import Path

def formula(args,p,base_y,near,i,incident):
    x,B,F,D,K=args
    rows=set()
    def add(row):
        c=frozenset(row)-{-TRUE}
        if TRUE not in c and not any(-t in c for t in c):rows.add(c)
    def pin(q,on):
        if on:
            for t in q:add([t])
        else:add(-t for t in q)
    q=p|{i}
    for row in B:add(row)
    for row in F:
        add(toggled(row,p))
        add(toggled(row,q))
    flags=set()
    for j,(_,a,_) in enumerate(K):
        pin(a,j in base_y)
        pin(toggled(a,p),j in near)
        if j in incident:
            f=TRUE+j+1
            flags.add(f)
            t=-f if j in near else f
            terms=toggled(a,q)
            for lit in terms:add([-t,lit])
            add([t]+[-lit for lit in terms])
    for a in D.values():pin(toggled(a,q),all(holds(x,t) for t in a))
    return rows,flags

def project(*args):return Project(*formula(*args))

def run(args,oracle=None,cap=40):
    x,B,F,D,K=args
    ix=Nearest(*args)
    if ix.count!=1:return
    d,old,new=ix.select(0,Work())
    p={i for i in x if old[i]!=new[i]}
    near=ix.active^d
    incident=defaultdict(set)
    for j,(_,a,_) in enumerate(K):
        assert len(a)<=2
        for i in scope(a)-p:incident[i].add(j)
    ids=sorted(incident,key=lambda i:(-len(incident[i]),i))[:cap]
    overlap=Counter()
    stats=Counter()
    rows=[]
    truth=set()
    for i in ids:
        memory()
        z=project(args,p,ix.active,near,i,incident[i])
        count=z.n-int(z.accepts(set()))
        if oracle is not None:
            actual=set()
            for u in oracle:
                v=toggle(u,p)
                t=toggle(v,{i})
                if valid(u,B) and valid(v,F) and valid(t,F) and labels(u,ix.obs)==ix.active and labels(v,ix.obs)==near and labels(t,D)==labels(x,D):
                    changed=frozenset(labels(t,ix.obs)^near)
                    if changed:
                        actual.add(changed)
                        assert z.accepts({TRUE+1+j for j in changed})
            assert count==len(actual)
            truth.update(actual)
        rows.append((count,i,len(incident[i]),len(z.rev) if z.n else 0))
        if count:
            neighbors=set().union(*(scope(K[j][1]) for j in incident[i])) & (set(ids)-{i})
            for h in sorted(neighbors):
                common=incident[i]&incident[h]
                candidates=set()
                for a,b in product((0,1),repeat=2):
                    t={i:a,h:b}
                    changes=frozenset(j for j in common if all(holds(t,l) for l in K[j][1])!=(j in near))
                    if changes:candidates.add(changes)
                for changed in candidates:
                    stats["overlap"]+=1+len(changed)
                    if stats["overlap"]>2000000:raise OverflowError("overlap")
                    if z.accepts({TRUE+1+j for j in changed}):overlap[changed]+=1
        stats.update(z.work)
    assert max(overlap.values(),default=0)<=2
    duplicates=sum(c==2 for c in overlap.values())
    total=sum(a for a,*_ in rows)-duplicates
    if oracle is not None:assert total==len(truth)
    return total,duplicates,sorted(rows,reverse=True),dict(stats),sorted(p),len(incident)

if __name__=='__main__':
    prior=(Path(__file__).parent.parent/'slack739/ratios.log').read_text().splitlines()
    for key,args in cases():
        line=next((s for s in prior if s.startswith(str(key)+' ') and s.split()[-3]=='1'),None)
        if not line:continue
        if key not in [((80,64),5),((80,64),7),((24,16),5),((24,16),7),((32,24),7)]:continue
        assert len(args[0])<=1200
        try:
            t=run(args,cap=1200)
            target=int(line.split()[-2])
            assert 0<=t[0]<=target
            print('ok',key,target,target-t[0],t[0],t[1],t[2][:12],*t[3:])
        except (OverflowError,RecursionError) as e:print('unknown',key,str(e))

