from support667 import samples, reach
from source668 import records
from lift_constraints import constraints
from lift_front import LiftFront
from repair_rules import valid, labels, holds, toggle
from attached_rules import TRUE
from order_blocks import Work
from collections import defaultdict,Counter
from pathlib import Path
import json

def certify(x,base,rows,D,K,w):
    cnf,costs=constraints(x,rows,D,K,w)
    R=reach(cnf,w)[0]&x.keys()
    fix=lambda i:i if x[i] else -i
    strict=set()
    guard=set(base)
    guard.update((fix(i),) for i in R)
    for r in rows:
        w.charge('check',len(r))
        if TRUE in r or any(-t in r for t in r):continue
        e={t for t in r if abs(t) not in R and t!=-TRUE}
        if e:
            guard.add(tuple(sorted(e)))
            if len(e)<len(r):strict.update(map(abs,e))
    for a in [*D.values(),*(z[1] for z in K)]:
        w.charge('check',len(a))
        if -TRUE in a or any(-t in a for t in a):continue
        s=set(a)-{TRUE}
        e={t for t in s if abs(t) not in R}
        if not e or e==s:continue
        strict.update(map(abs,e))
        if not all(holds(x,t) for t in e):
            guard.add(tuple(sorted(-t for t in e)))
        else:
            assert all(holds(x,t) for t in s)
            guard.update((t,) for t in e)
    assert valid(x,guard)
    return R,guard,guard|{(fix(i),) for i in strict}

def cubes(x,guard,K,D,w):
    # Keep at least one independent, true literal per guard.
    conflicts=defaultdict(list)
    for r in guard:
        if TRUE in r or any(-t in r for t in r):continue
        edge=frozenset(abs(t) for t in r if holds(x,t))
        assert edge
        for t in edge:conflicts[t].append(edge)
    def witnesses(observed):
        out=defaultdict(list)
        for j,pair in enumerate(observed):
            if -TRUE in pair or any(-t in pair for t in pair):continue
            for i in {abs(t) for t in pair}-{TRUE}:
                if all(holds(x,t) for t in pair if abs(t)!=i):
                    block={abs(t) for t in pair if abs(t) not in (i,TRUE)}
                    out[i].append((block,j))
        return out
    bypath=witnesses([p for path,p,n in K])
    bylabel=witnesses(list(D.values()))
    results=[]
    for docs in [None,bypath,bylabel]:
        selected=set()
        frozen=set()
        ids=[]
        for i in sorted(x,key=lambda i:(len(conflicts[i]),i)):
            w.charge('greedy',len(conflicts[i]))
            if i in frozen or any(e-{i}<=selected for e in conflicts[i]):continue
            if docs is not None:
                w.charge('observation',len(docs[i]))
                choices=[(len(b-frozen),j,b) for b,j in docs[i] if not selected&b]
                if not choices:continue
                _,j,block=min(choices)
                ids.append((i,j))
                frozen.update(block)
            selected.add(i)
        assert selected.isdisjoint(frozen)
        results.append((selected,ids))
    return results

def test(p,j,V,B,T,D,x,r,K):
    w=Work()
    R,G,H=certify(x,B,B|T,D,K,w)
    A=cubes(x,G,K,D,w)
    L=cubes(x,H,K,D,w)
    print('region',p,j,len(V),len(R),len(G),len(H),[len(s) for s,ids in A],[len(s) for s,ids in L],dict(w))
    print('data',json.dumps([p,j,sorted(R),sorted(G),[[sorted(s),ids] for s,ids in A]]))
if __name__=='__main__':
    K={p:[(path,(r,g),n) for path,t,r,g,n in chunks] for p,chunks in records()}
    for a in samples():test(*a,K[a[0]])
