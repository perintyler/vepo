from tree633 import *
from tiny632 import graphmap
from contextlib import redirect_stdout
from io import StringIO
def validate(T,Xs):
    code=Code()
    for i,(K,A,B) in T.items():
        assert not A&B
        R={sum(1<<j for j,b in enumerate(K) if X&b):int(bool(Y&i)) for X,Y in Xs.items()}
        assert [sum(1<<j for j,y in R.items() if y==f) for f in (0,1)]==[A,B]
        for s in range(1<<len(K)):
            if not s&1 or s.bit_count()>=len(K):continue
            seen={(x&s,v) for x,v in R.items()}
            assert len(seen)!=len(set(x for x,v in seen))
        @cache
        def depth(S):
            if len({R[x] for x in S})<=1:return 0
            return 1+min(max(depth(tuple(x for x in S if x&b)),depth(tuple(x for x in S if not x&b))) for b in bits((1<<len(K))-2) if len({bool(x&b) for x in S})>1)
        res,root=adaptive(code,K,A,B,Work())
        assert res==max(depth(tuple(x for x in R if x&1==f)) for f in [0,1])
        for x,y in Xs.items():assert code.eval(root,x)[0]==bool(y&i)
        depth.cache_clear()
def tiny():
    rng=Random(633)
    for rep in range(160):
        n=rng.randint(2,7)
        O=[1<<j for j in range(n)]
        rng.shuffle(O)
        Xs={x:rng.randrange(1<<n) for x in range(1<<n) if rng.randrange(2)}
        if not Xs:Xs[0]=0
        with redirect_stdout(StringIO()):
            T=tables(graphmap(Xs,O),union(O),O,Work())
        for i,(K,A,B) in T.items():
            for m in range(1<<n):
                if (m|i).bit_count()>=len(K):continue
                seen={(x&(m|i),int(bool(y&i))) for x,y in Xs.items()}
                assert len(seen)>len(set(x for x,v in seen))
        validate(T,Xs)
    print("tiny",rep+1)
    for Xs in [{0:0,2:8,3:0,7:8},{x:64*((x>>(2+(x&3)))&1) for x in range(64)}]:
        n=max(Xs).bit_length()+1
        O=[1<<i for i in range(n)]
        t=O[-1]
        T=tables(graphmap(Xs,O),union(O),O,Work())
        validate(T,Xs)
        K,A,B=T[t]
        print("control",len(K)-1,adaptive(Code(),K,A,B,Work())[0])
if __name__=="__main__":tiny()
