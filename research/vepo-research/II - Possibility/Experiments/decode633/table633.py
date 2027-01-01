from support633 import *
def table(diag,i,S,w):
    states,u=diag
    K=[i,*bits(S)]
    assert i&S==0 and len(K)<=15
    rank={t:1<<j for j,t in enumerate(K)}
    n=1<<len(K)
    U=(1<<n)-1
    a=[1]
    for b,row in states[1:]:
        v=0
        w.charge("project",len(row))
        for f,g,q in row:
            shift=f*rank.get(b,0)+(g*n if b==i else 0)
            v|=a[q]<<shift
        w.charge('lanes',(v.bit_length()+63)//64)
        a.append(v)
    A,B=a[u]&U,a[u]>>n
    assert not A&B and B<=U
    return tuple(K),A,B
def tables(diag,seed,O,w):
    S=supports(diag,seed,O,w)
    T={}
    for i in O:
        K,A,B=table(diag,i,S[i],w)
        T[i]=K,A,B
    return T
def answer(T,X):
    Y=0
    for i,(K,A,B) in T.items():
        index=sum(1<<j for j,b in enumerate(K) if X&b)
        assert (A|B)>>index&1
        if B>>index&1:Y|=i
    return Y
def summary(T):
    kinds=Counter()
    for i,(K,A,B) in T.items():
        if not B:kinds["always0"]+=1
        elif not A:kinds["always1"]+=1
        elif len(K)>1:kinds["other"]+=1
        elif A==1:kinds["copy"]+=1
        else:kinds["invert"]+=1
    print("summary",kinds,sum(1<<len(K) for K,A,B in T.values()),sum((A|B).bit_count() for K,A,B in T.values()),sum(len(K)-1 for K,A,B in T.values()))
if __name__=="__main__":
    left,right,key,W,o,x,y,target,prog,diag,seed,O=instance()
    w=Work()
    try:
        T=tables(diag,seed,O,w)
        summary(T)
        H,get,clear=compare(o,x,target,Work())
        for k,n in H.items():
            X=get(k,n//2)
            assert answer(T,X)==evaluate(o,X,prog)[0]
        clear()
    finally:print(dict(w))
