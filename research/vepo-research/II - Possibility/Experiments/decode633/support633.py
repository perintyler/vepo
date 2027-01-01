from stream632 import *
def instance():
    left,right,key,W,A,B=real()
    o,x,y=both(W,A,B)
    favor632.prefer=1
    target,prog=favor632.build(o,x,y,W)
    diag=graph(o,x,prog,Work())
    seed=union(key[j] for j in [126,596,600,608,634])
    O=list(schedule(o,diag,seed))
    return left,right,key,W,o,x,y,target,prog,diag,seed,O
def supports(diag,seed,O,w):
    L=links(diag,union(O),w)
    print("antichain",sum(map(len,L.values())),max(map(len,L.values())),dict(w))
    @cache
    def hit(T):
        if not T:return 0
        w.charge('states',1,200000)
        w.charge('cells',len(T),2000000)
        edge=min(T,key=int.bit_count)
        assert edge
        w.charge("branch",edge.bit_count()*len(T))
        return min((b|hit(tuple(t for t in T if not t&b)) for b in bits(edge)),key=int.bit_count)
    known=seed
    out={}
    try:
        for i in O:
            known|=i
            T=tuple(sorted({z&known for z in L[i]}))
            out[i]=hit(T)
        return out
    finally:hit.cache_clear()
if __name__=="__main__":
    *_,diag,seed,O=instance()
    w=Work()
    try:
        sup=supports(diag,seed,O,w)
        print('extra',Counter(b.bit_count() for b in sup.values()))
    except OverflowError as e:print('limit',e)
    finally:print(dict(w))
