from strict299 import *
def minimum(cores,w):
    @lru_cache(None)
    def rec(rows):
        w.charge('subproblems',1,50000)
        if not rows:return frozenset({0})
        best=set()
        size=10**6
        for p in labels(rows[0]):
            Y=rec(tuple(c for c in rows if not c>>p&1))
            k=next(iter(Y)).bit_count()+1
            if k<size:best.clear();size=k
            if k==size:best.update(y|1<<p for y in Y)
            w.charge('visits',len(Y)+len(rows))
        w.charge('stored_hits',len(best),200000)
        return frozenset(best)
    return sorted(rec(tuple(sorted(set(cores),key=lambda c:(c.bit_count(),c)))))
def classify(path,C,w):
    G=propagate(path,C,w)
    f=Ports(path,G,C,w)
    x,cores=master(f,8,w)
    H=minimum(cores,w)
    assert x==H[0]
    print("minimum",x.bit_count(),len(H),flush=True)
    Y=[u for u in H if f.eval(f.V^u)<=8]
    print("index",len(Y),w,flush=True)
    Z=[];W=[];K=Counter()
    for u in Y:
        fixed,why=strict(path,C,u,8,w)
        if why=='width' or fixed is None:
            S,R,M=collapse(path,C,u,{})
            idx,F,_,_=index(S,R,w)
            if max(f.bit_count()for f in F)>8:K['width']+=1;continue
        Z.append(u)
        if fixed is None:
            K[str(why[:2])]+=1
        else:
            W.append(u)
            print("survivor",list(labels(u)),len(fixed))
    print("outcome",len(Z),len(W),K,w,flush=True)
    return Z,W
if __name__=='__main__':
    D,path,B,L,C=build(sys.argv[1],Work())
    w=Work()
    try:
        Z,W=classify(path,C,w)
        if not W:
            for u in Z[:3]:
                try:
                    print("lift",list(labels(u)),flush=True)
                    Q,v=lift(path,C,u,Work())
                    if v<=8:
                        print("witness",sha256(json.dumps(Q).encode()).hexdigest())
                        break
                except OverflowError as e:print("cap",str(e))
    except OverflowError as e:print("limit",str(e),w)
