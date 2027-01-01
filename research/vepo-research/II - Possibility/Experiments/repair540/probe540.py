from native539 import *
from itertools import product
from contextlib import redirect_stdout
from io import StringIO

def probe(a):
    run=native()
    streams=dict(zip(a.atlas.paths,a.atlas.streams))
    q='crates/vepo-project/src/reconcile.rs'
    p='crates/vepo-project/src/lib.rs'
    assert root(p) and any(not g and any(q in c for c in targets(p,b)) for g,b in streams[p])
    s=streams[q]
    assert any(not g and b for g,b in s)
    ids=sorted({a.atlas.rep[abs(g)] for g,b in s if g})
    assert ids==[2005,2006,2007,2008]
    def literals(bits):
        return frozenset(i if v else -i for i,v in zip(ids,bits) if v is not None)
    ok=[]
    bad=[]
    for bits in product([False,True],repeat=4):
        x=dict(zip(ids,bits))
        buf=b''.join(b for g,b in s if not g or x[a.atlas.rep[abs(g)]]==(g>0))
        out=StringIO()
        with redirect_stdout(out):z=run('local',{q:buf},True)
        print('tested',int(''.join(str(int(b)) for b in bits),2),sha256(buf).hexdigest(),z,out.getvalue().splitlines()[0][:120])
        (ok if z else bad).append(literals(bits))
    cubes=set()
    for bits in product([None,False,True],repeat=4):
        S=literals(bits)
        if not any(S<=y for y in ok):cubes.add(S)
    primes=[S for S in cubes if not any(T<S for T in cubes)]
    assert all(any(S<=y for S in primes) for y in bad)
    return sorted(tuple(sorted(-i for i in S)) for S in primes)

if __name__=='__main__':
    a=Attached(*map(read_snapshot,REFS))
    cuts=probe(a)
    print('cuts',cuts)
    N,M,L=load()
    print('margins',[(i,(N-2*M[i])/N) for i in range(2005,2009)])
    print('bounds',[(j,certificate(N,M,cuts+constraints(l),set())[0]/N) for j,l in enumerate(L)])
