from functools import cache
from itertools import combinations
from test_outages import trials
from outages import design, Unsupported
if not __debug__: raise RuntimeError

def laminar(n):
    # Generate by adding a higher mask, checking pairwise compatibility.
    def visit(sofar):
        yield sofar
        for x in range(sofar[-1]+1 if sofar else 1,1<<n):
            if all(not x&y or x&y==y for y in sofar):
                yield from visit(sofar+(x,))
    yield from visit(())

def on(n):
    global states
    U=(1<<n)-1
    masks=[{i for i in range(n) if x>>i&1} for x in range(1<<n)]
    @cache
    def best(possible,unread):
        global states
        states+=1
        assert states<=300000
        if len(possible)==1:
            return int(unread!=possible[0])
        answer=n
        for test in range(1,1<<n):
            if test&~unread: continue
            gone=tuple(x for x in possible if x&test)
            live=tuple(x for x in possible if not x&test)
            if gone and live:
                answer=min(answer,1+max(best(gone,unread),best(live,unread^test)))
        return answer
    seen=0
    gaps=[0,0]
    for family in laminar(n):
        paths=[masks[x] for x in family]
        obtained=trials(range(n),paths)
        exact=best((0,)+family,U)
        assert exact<=obtained<=max(1,len(family).bit_length()+1)
        gaps[obtained-exact]+=1
        seen+=1
    print(n,seen,gaps,"cumulative states",states,flush=True)
states=0
for n in range(1,6): on(n)
for h in range(1,9):
    n=1<<h
    nodes=[range(i,i+(1<<j)) for j in range(h+1) for i in range(0,n,1<<j)]
    worst=trials(range(n),nodes)
    assert h<2 or worst==h+2
    print("binary",h,n,worst,2*h)
for n in (3,4,8,16,32):
    paths=range(n)
    try: design(paths,[set(paths)-{i} for i in paths])
    except Unsupported: pass
    else: raise AssertionError
    print("chain and star",n,trials(paths,[range(i+1) for i in paths]),trials(paths,[[i] for i in paths]))
