from verify349 import *
from splice341 import hybrid,encode,Solver,graphs,sizes,files
from residual349 import discover
for a,b,V,C,rep,R,L in records():
    if a not in (32,16,8):continue
    k=1 if a==32 else 4
    w=Work()
    U,T=discover(L,R,w,k)
    active={t&U for t in T if len(t&U)>1}
    print("window",a,b,k,len(U),files(U,L),len(active),flush=True)
    with Solver()as s:
        s.add(encode(set(L),R,L,U,k+1))
        for t in sorted(active,key=sorted):s.add('\n'.join(hybrid(R,t,U,w)))
        status=s.check()
        print('status',status,s.used,s.size,flush=True)
        if status!='sat':continue
        X,Y=s.values(set(L),U)
        assert files(X^Y,L)>k
        A,B=graphs(X,Y,R,w)
        print("reduced",len(X^Y),sizes(A,L,w)[:8],sizes(B,L,w)[:8])
        p,q=[{i for i in rep if rep[i]in state}for state in [X,Y]]
        print("original",verify(V,C,p,q))
        print("models",*(hex(sum(1<<i for i in state))for state in [p,q]),flush=True)
