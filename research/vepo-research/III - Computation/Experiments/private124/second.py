from itertools import combinations

def cover(group,paths):
    for k in range(len(paths)+1):
        for cols in combinations(paths,k):
            if sum(s.isdisjoint(cols) for s in group)<=k:
                return list(cols)
    raise ValueError('invalid incidence')

def tour(group,paths,visit,choose=cover):
    cols=choose(group,paths)
    if not cols:return
    last=cols[-1]
    outside=[i for i,s in enumerate(group) if s.isdisjoint(cols)]
    unknown=set(range(len(group)))
    active=set()
    seen=set()
    def ask(p,ids):
        if not ids:return
        live=set(visit(p,ids))
        active.update(live)
        unknown.difference_update(ids)
        seen.update((p,i if p in group[i] else None) for i in live)
    for p in cols:
        ids=[i for i in sorted(unknown) if p in group[i]]
        if p==last:
            ids.extend(i for i in sorted(active) if p in group[i])
            donor=next((i for i in sorted(active) if p not in group[i]),None)
            if donor is not None:
                ask(p,ids+[donor])
                break
        if outside:ids.append(outside.pop())
        ask(p,ids)
    assert len(unknown)<=1
    order=[p for p in paths if p!=last]
    if unknown:
        i,=unknown
        order.sort(key=lambda p:p not in group[i])
    for p in order:
        ids=[i for i in sorted(active|unknown) if p in group[i] and (p,i) not in seen]
        if (p,None) not in seen:
            donor=next((i for i in sorted(active) if p not in group[i]),None)
            if donor is not None:ids.append(donor)
        ask(p,ids)
    assert not unknown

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
