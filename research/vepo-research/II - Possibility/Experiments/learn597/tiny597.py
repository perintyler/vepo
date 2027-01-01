from inspect597 import *
from contextlib import redirect_stdout
from io import StringIO
rng=Random(597)
w=Work()
with redirect_stdout(StringIO()):
    for trial in range(120):
        n=6
        A={i+1:False for i in range(n)}
        C=[]
        for _ in range(9):
            a,b,c=rng.sample(range(1,n+1),3)
            C.append((-a,-b,c))
        T=[[(rng.choice([-1,1])*rng.randint(1,n),)] for _ in range(5)]
        W=[rng.randint(1,9) for _ in T]
        rows=C+[t[0]+(pay+i,) for i,t in enumerate(T)]
        dag,B=solve(rows,[(i+1,) for i in range(4)],w)
        F={t-pay:u for t,u in B.items() if pay<=t<TRUE}
        H={}
        for i in range(3):
            P=charge(dag,F,H,W,w)
            proof=defaultdict(list)
            R=reach(dag,B,P,T,rows,w,proof)
            X,bad,gaps=test(dag,R,P,A,rows,w,list(range(4)))
            if not bad:break
            strengthen(dag,B,P,proof,bad,rows,H,w)
        for s in range(16):
            best=sum(W)+1
            J=[q for q,u in H.items() if next(values(dag,[u],s))]
            for x in range(64):
                w.charge('try',1)
                if s&x!=s:continue
                z={k:bool(x>>(k-1)&1) for k in A}
                if not all(satisfies(r,z) for r in C):continue
                y={i for i,t in enumerate(T) if not satisfies(t[0],z)}
                assert all(y.intersection(q) for q in J)
                best=min(best,sum(W[i] for i in y))
            loss=sum(W[i] for i,u in P.items() if next(values(dag,[u],s)))
            assert loss<=best
            if not any(values(dag,[u for _,u in gaps],s)):assert loss==best
print('tiny',dict(w))
