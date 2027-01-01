from nav661 import *
from random import Random
def tiny():
    D={0:(1,2)}
    B=set()
    T={(-1,),(-2,)}
    V={1,2}
    P=Projection(V,sorted(T),D)
    w=Work()
    tests=conditions(P,*joint(V,[],D,sorted(T),w),w)
    assert {frozenset(set(t)) for t in T}=={frozenset(next(iter(z))) for row in tests for z in row}
    T={(-1,),(-1,2),(-1,-2)}
    D={0:(1,TRUE)}
    C=cuts(requirements(Projection(V,sorted(T),D),*joint(V,B,D,sorted(T),w),w),w)
    assert set(C)=={frozenset([(-1,),r]) for r in T-{(-1,)}}
    rng=Random(661)
    total=0
    for _ in range(240):
        V=set(range(1,6))
        def row():return tuple(i*rng.choice([-1,1]) for i in rng.sample(sorted(V),2))
        D={i:row() for i in range(4)}
        B={row() for _ in range(2)}
        T={row() for _ in range(4)}-B
        universe=[dict(enumerate(bits0,1)) for bits0 in product([False,True],repeat=5)]
        def maxima(G):
            q=[labels(x,D) for x in universe if valid(x,G)]
            return {frozenset(s) for s in q if not any(s<t for t in q)}
        full=maxima(B|T)
        if not full:continue
        try:
            P=Projection(V,sorted(B|T),D)
            W=Projection(V,sorted(B),D)
            from contextlib import redirect_stdout
            import io
            with redirect_stdout(io.StringIO()):target,H=subsets(P,W,D,w)
            tests=requirements(target,*joint(V,sorted(B),H,sorted(T),w),w)
            C=cuts(tests,w)
            n,rank,unrank,*_=book(C,T,w)
            seen=set()
        except ValueError:
            raise
        for indicators in product([False,True],repeat=len(T)):
            selected={r for r,b in zip(sorted(T),indicators) if b}
            actual=all(any(z<=selected for z in terms) for terms in tests)
            assert actual==(maxima(B|selected)==full)
            assert actual==all(selected&c for c in C)
            if actual:
                i=rank(selected)
                assert unrank(i)==selected
                seen.add(i)
            total+=1
        assert seen==set(range(n))
    print('toy',total,dict(w))

tiny()
