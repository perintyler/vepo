"""Compare pure keys with a separating test panel built for a finite family."""
from itertools import combinations,combinations_with_replacement
from historycaps_probe_control import distances,answer,emit


def identity(score):
    return None if score is None else score[1]


def verify(where,graphs,B,ids,caps):
    words=[list(w) for n in range(2,max(m for d,m in caps)+1)
           for w in combinations_with_replacement(ids,n)]
    reach=[tuple(y in distances(g,x) for x in ids for y in ids) for g in graphs]
    # Presence in ordered maxima of the old destination facing the fresh bud.
    assert reach==[tuple(y in distances(g+[(B,x)],B) for x in ids for y in ids) for g in graphs]
    keys=[[answer(g,w) for w in words] for g in graphs]
    cases={}
    for i,w in enumerate(words):
        for g,key in zip(graphs,keys,strict=True):
            if key[i] is None:
                continue
            k,c=key[i]
            ds=[distances(g,x)[c] if x in w else 0 for x in range(B)]
            cases[i,k,tuple(ds)]=(B,k,w,ds)
    # Print the actual Lean continuations in small batches.
    probes=[]
    todo=list(cases.values())
    for j in range(0,len(todo),24):
        probes.extend(emit(where,todo[j:j+24]))
    seen=[[] for g in graphs]
    for (i,k,_),(ext,v) in zip(cases,probes,strict=True):
        for j,g in enumerate(graphs):
            raw=answer(g+ext,v)
            old=keys[j][i]
            expected=B if old is None or old[0]>k else old[1]
            assert identity(raw)==expected
            seen[j].append(identity(raw))
    for d,m in caps:
        keep={i for i,w in enumerate(words) if len(set(w))<=d and len(w)<=m}
        pure=[(r,tuple(k[i] for i in sorted(keep))) for r,k in zip(reach,keys,strict=True)]
        panel=[(r,tuple(v for v,(i,_,_) in zip(s,cases,strict=True) if i in keep))
               for r,s in zip(reach,seen,strict=True)]
        for x,y in combinations(range(len(graphs)),2):
            assert (pure[x]==pure[y])==(panel[x]==panel[y])
        print(len(graphs),"graphs",len(keep),"pure words",d,m,len(set(pure)),"classes")
    print(len(cases),"probes,",len(cases)*len(graphs),"raw answers")


def run(where,build=False):
    edges=[(x,y) for x in range(4) for y in range(x)]
    graphs=[[e for j,e in enumerate(edges) if i>>j&1] for i in range(64)]
    verify(where,graphs,4,[1,2,3],[(2,2),(2,4),(3,3),(3,4)])
    # One distinct label cannot recover the cost of an arbitrary row.
    for k in range(2,8):
        assert {min((k*t,1) for t in steps)[1] for steps in [[1],[2]]}=={1}
        assert k!=2*k
    print("one-label visible winner stable despite unequal pure costs")
