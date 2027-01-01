from stream import invariant, bfs
from math import inf

def observed(g,xs):
    rows={s:bfs(g,s) for s in xs}
    heads=list(dict.fromkeys(s for s in xs if not any(x!=s and rows[x][s]!=inf for x in xs)))
    def best(word):
        if len(word)<2: return None
        score,v=min((sum(rows[x][i] for x in word),i) for i in range(len(g)))
        return None if score==inf else v
    return heads,best(heads),best(xs)

def simulate(g,xs,exact):
    order=list(dict.fromkeys(xs))
    seen=set(order)
    known=[()]*len(g)
    dead=False
    start=0
    calls=0
    last=0
    passes=0
    # Replay exact decision at geometric sizes after cheap layer cut has failed.
    while start<len(order):
        end=len(order)
        for i in range(start,end):
            if not dead and len(order)==i+1:
                assert observed(g,xs)==observed(known,xs)
                return i,calls,passes,'single'
            u=order[i]
            known[u]=g[u]
            dead|=not g[u]
            for v in g[u]:
                if v not in seen:
                    order.append(v)
                    seen.add(v)
        pending=set(order[end:])
        if not dead and len(pending)>1 and all(not(pending & set(g[x])) or pending<=set(g[x]) for x in order[start:end]):
            assert observed(g,xs)==observed(known,xs)
            return end,calls,passes,'multi'
        start=end
        if exact and 0<len(pending)<=64 and end>=2*last:
            last=end
            calls+=1
            # Restrict the universe to discovered rows and preserve lexical rank.
            ids=sorted(seen)
            ix={v:i for i,v in enumerate(ids)}
            prefix=[tuple(ix[p] for p in known[v]) for v in ids]
            passes+=len(ids)+sum(map(len,prefix))
            if invariant(prefix,[ix[p] for p in pending],[ix[x] for x in xs]):
                assert observed(g,xs)==observed(known,xs)
                return end,calls,passes,'exact'
    return start,calls,passes,'replayed'

def fixtures(n):
    chain=[()]+[(x-1,) for x in range(1,n)]
    yield 'asymmetric',chain+[(),(),(n,n-1),(n,n-1,n+1)],(n+2,n+3)
    yield 'symmetric',chain+[(n-1,),(n-1,)],(n,n+1)
    yield 'independent',chain+[()]+[(n+x-1,) for x in range(1,n)],(n-1,2*n-1)
    yield 'unequal distances',chain+[(n-1,),(n-2,n-1),(n,n-1),(n+1,n-1)],(n+2,n+3)
for name,g,xs in fixtures(1024):
    print(name,simulate(g,xs,False),simulate(g,xs,True))
