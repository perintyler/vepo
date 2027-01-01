from bound632 import *
from narrow630 import compare
def schedule(o,diag,seed):
    U=union(o)
    S=seed
    for _ in o:
        if S==U:break
        add=U&~(S|blocked(diag,S,Work()))
        assert add
        yield from bits(add)
        S|=add
    assert S==U
    yield from bits(seed)
def emit(diag,seed,order,initial,stream,w):
    states,u=diag
    known=seed
    value=initial
    assert not value&~known
    Y=0
    for bit in order:
        if not bit&seed:
            known|=bit
            if next(stream):value|=bit
        @cache
        def choice(p):
            if p==0:return (0,0)
            w.charge("visited",1)
            i,R=states[p]
            for f,g,z in R:
                if not i&known or f==bool(i&value):
                    tail=choice(z)
                    if tail!=None:return (tail[0]|i*f,tail[1]|i*g)
            return None
        try:Y|=choice(u)[1]&bit
        finally:choice.cache_clear()
    return Y
def check():
    left,right,key,W,A,B=real()
    o,x,y=both(W,A,B)
    favor632.prefer=1
    target,program=favor632.build(o,x,y,W)
    certify(o,x,y,W,target,program,Work())
    diag=graph(o,x,program,Work())
    H,get,clear=compare(o,x,target,Work())
    seed=union(key[j] for j in [126,596,600,608,634])
    print("seed",[[j for j in key if key[j]==t] for t in bits(seed)])
    O=list(schedule(o,diag,seed))
    print("order",[min(j for j in key if key[j]==b) for b in O])
    assert len(O)==len(set(O))==len(o)
    w=Work()
    for k,count in sorted(H.items()):
        X=get(k,count//2)
        Y=emit(diag,seed,O,X&seed,iter([bool(t&X) for t in O if t&~seed]),w)
        assert Y==evaluate(o,X,program)[0]
        assert sum(W[t] for t in bits(X^Y))==k
        lift(left,key,X,w)
        lift(right,key,Y,w)
        w["tested"]+=1
    clear()
    print("stream",dict(w))
if __name__=="__main__":check()
