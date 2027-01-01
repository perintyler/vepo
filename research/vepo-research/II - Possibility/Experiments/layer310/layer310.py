from forest309 import *
def load310(folder):
    D,path,B,L,C=build(folder,Work())
    rows,f=compile309(D,B,Work())
    R=sorted(set(C)|set(rows))
    F,u,cores=lower309(path,R,Work())
    return D,path,B,R,F,cores
def peak(F,T,w):
    G={p:list(labels(F.next[p]&T))for p in labels(T)}
    w.charge("graphs",len(G)+sum(map(len,G.values())))
    w.charge("masks",1,5000)
    best=F.base
    for row in scc(G):
        X=union(F.visit[i]for i in row)&union(F.returning[i]for i in row)
        w.charge("regions",X.bit_count())
        best=max(best,union(F.files[i]for i in labels(X)).bit_count())
    return best
def options310(path,C,F,cores,w):
    H=minimum(cores,w)
    print("candidates",len(H),w,flush=True)
    G=propagate(path,C,w)
    V=[]
    for i,u in enumerate(H):
        T=F.V^u
        k=peak(F,T,w)
        if i<10:assert F.eval(T)==direct(path,G,C,T,w)==k
        if k<=8:V.append(u)
    print("width",len(V),w,flush=True)
    return V
def counts(path,u,bonus=None):
    return {p:1+int(u>>p&1)+int(p==bonus)for p in sorted(set(path.values()))}
def prune(path,C,V,w):
    ok=[];failed=[];hist=Counter()
    for u in V:
        limits=counts(path,u)
        D,r=domain(path,C,limits,8,w)
        hist[r[:3]]+=1
        if D:ok.append((limits,D))
        else:failed.append((u,r))
    print("strict",len(ok),hist,w)
    return ok,failed
if __name__=='__main__':
    D,path,B,C,F,cores=load310(sys.argv[1])
    w=Work()
    try:
        V=options310(path,C,F,cores,w)
        ok,failed=prune(path,C,V,w)
        if not ok:
            for u,r in failed:
                if r[0]!='conflict':continue
                limits=counts(path,u,r[2])
                z,why=domain(path,C,limits,8,w)
                print("try",list(labels(u)),r[2],why,w)
                if z:break
    except OverflowError as e:print("limit",e,w)
