from itertools import combinations

def cover(group,paths):
    for k in range(len(paths)+1):
        for cols in combinations(paths,k):
            if sum(s.isdisjoint(cols) for s in group)<=k:
                return list(cols)
    raise ValueError('invalid incidence')

def tour(group,paths,visit,choose=cover):
    paths=list(paths)
    assert all(s and set(s)<=set(paths) for s in group)
    cols=choose(group,paths)
    unknown=set(range(len(group)))
    active=set()
    deferred=[]
    while paths and (unknown or active):
        outside=[i for i in sorted(unknown) if group[i].isdisjoint(cols)]
        assert len(outside)<=len(cols)
        donor=next(((p,i) for p in paths for i in sorted(active) if p not in group[i]),None)
        if donor is None:
            p=cols[0] if unknown else paths[0]
            b=outside[0] if outside else None
        else:
            p,b=donor
        indices=[i for i in sorted(active|unknown) if p in group[i]]
        if b is not None:indices.append(b)
        live=set(visit(p,indices)) if indices else set()
        active.update(live)
        unknown.difference_update(indices)
        if b not in live and unknown:deferred.append(p)
        paths.remove(p)
        if p in cols:
            cols.remove(p)
            if donor and len(outside)>len(cols):
                cols.append(next(x for x in paths if x not in cols))
    assert not unknown
    for p in deferred:
        i=next((i for i in sorted(active) if p not in group[i]),None)
        if i is not None:
            result=visit(p,[i])
            assert set(result)=={i}

from itertools import combinations_with_replacement as multisets
from functools import cache
from collections import Counter
import sys
print(sys.version)
states=0
def game(g,P):
    n=len(g)
    keys=lambda i,j:(j,i if j in g[i] else -1)
    @cache
    def opt(U,A,D):
        global states
        states+=1
        assert states<=50000
        if not U and all(keys(i,j) in D for i in A for j in P):return 0
        best=100
        for j in P:
            choices=[i for i in sorted(A|U) if keys(i,j) not in D]
            for m in range(1,1<<len(choices)):
                test=frozenset(i for r,i in enumerate(choices) if m>>r&1)
                fresh=sorted(test&U)
                if len({keys(i,j) for i in test})<len(test):continue
                worst=0
                for a in range(1<<len(fresh)):
                    live=A|{i for r,i in enumerate(fresh) if a>>r&1}
                    worst=max(worst,1+opt(U-test,live,D|{keys(i,j) for i in live&test}))
                    if worst>=best:break
                best=min(best,worst)
        assert best<100
        return best
    return opt(frozenset(range(n)),frozenset(),frozenset())

ct=Counter()
for p,N in [(1,6),(2,6),(3,5),(4,4)]:
    P=list(range(p))
    for n in range(1,N+1):
        for masks in multisets(range(1,1<<p),n):
            g=[{j for j in P if m>>j&1} for m in masks]
            q=len(cover(g,P))
            if n<=3 and p<=2 or n<=2 and p==3:
                opt=game(g,P)
                assert opt==p+q-1,(g,q,opt)
                ct['games']+=1
            peak=0
            for a in range(1<<n):
                key=lambda i,j:(j,i if j in g[i] else None)
                owed={key(i,j) for i in range(n) if a>>i&1 for j in P}
                dead={i for i in range(n) if not a>>i&1}
                ct['certificate']+=len(owed)+len(dead)
                tape=[]
                def visit(j,indices):
                    assert indices and len(indices)==len(set(indices))
                    tape.append((j,indices))
                    live=[]
                    for i in indices:
                        if a>>i&1:
                            owed.remove(key(i,j))
                            live.append(i)
                        else:dead.remove(i)
                    return live
                tour(g,P,visit)
                assert not owed and not dead
                peak=max(peak,len(tape))
                ct['schedules']+=1
                ct['actual']+=len(tape)
                ct['native_calls']+=p
                ct['native_positions']+=n*p
                ct['generic_budget']+=p+q
                assert ct['schedules']<=200000
            assert peak==p+q-1,(g,q,peak)
            ct['layouts']+=1
    print(p,ct,states,flush=True)
