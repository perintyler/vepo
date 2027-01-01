from trim826 import unsupported,Budget
from chord829 import solve,Direct
from width825 import FactoredSpectrum, Slice, extrema
from test_source_effects import exhaustive
from itertools import product
for m in range(1,17):
    x=dict.fromkeys(range(1,m+2),False)
    for tied in [True,False]:
        def price(i):return m*m+m+1-(0 if tied else i*i)
        tags=[(0,(i+1,),price(i)-i) for i in range(m+1)]
        common=[(1,tuple(-i for i in range(j+1,m+2)),1) for j in range(1,m+1)]
        chunks=tags+common
        args=(x,set(),set(),{},chunks)
        q=Slice(FactoredSpectrum(*args),1)
        b=[v for p,t,v in chunks]
        avg,lo,hi=extrema(q,b)
        assert q.total==m+1 and hi['k']==m+1 and lo['k']==(1 if tied else m+1)
        assert avg['ties']==(m+1 if tied else 1)
        for limit in [None,(0,0) if tied else (m,m*m)]:
            u=(1,price(0),1,frozenset({0}))
            v=u if tied else (m+1,price(m),1,frozenset(range(m,2*m+1)))
            front=solve(Direct(*args),1,b,Budget(),u,v)
            assert len(front)==(1 if tied else m+1)
            assert unsupported(front)==([] if tied else list(range(1,m)))
        if m<=7:
            ex=exhaustive(args,[dict(zip(x,s)) for s in product([True,False],repeat=m+1)])
            assert {(len(y),sum(b[j] for j in y)) for y,d in ex if d==1}=={(i+1,price(i)) for i in range(m+1)}
    print(m,q.total,lo['value'])
