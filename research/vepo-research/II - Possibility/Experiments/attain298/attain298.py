from ports297 import *
from packing import recipe,project292,pack
from verifier import run
def cohort():
    return sum(1<<p for p in (3,12,17,28,131,135,141,158,160,165,179,188,191))
def compress(path,C,Q,w):
    source=list(filter(bool,Q))
    best=source
    rng=Random(298)
    for j in range(120):
        P,L,rows=project292(path,C,source,w,rng if j>=8 else None)
        Q=pack(P,L,rows,j%2,(j//2)%4,rng,w)
        verify(path,C,Q,w)
        if len(Q)<len(best):best=Q
        assert len(best)>=21
        if len(best)==21:break
    print("compress",len(source),len(best),j,w)
    return best
def check(folder,D,R):
    run(folder,R)
    A={p:b''.join(D[t][p][a:b]for t,a,b in spans)for p,spans in R['partial'].items()}
    audit(D,A)
    T=parse(D,A)
    rows={b:mods(b) for b in T}
    mismatch=[(p,T[b],rows[b])for p,b in A.items()if src(p)and b and T[b]!=rows[b]]
    print("mismatches",mismatch)
    for t,X in enumerate(states(R,D,A)):
        assert not test(X,rows)
        print("modules",t,sum(len(rows[b])for p,b in X.items()if src(p)and b),test(X,T))
def trial(folder,dest):
    w=Work()
    D,path,B,L,C=build(folder,w)
    for h in [37,28,48]:
        status,Q=attempt(path,C,cohort(),h,8,Path(dest)/str(h))
        if Q:
            best=compress(path,C,Q,w)
            R=recipe(D,B,path,best)
            data=(json.dumps(R,sort_keys=True,separators=(',',':'))+'\n').encode()
            (Path(dest)/'route.json').write_bytes(data)
            (Path(dest)/'steps.json').write_text(json.dumps(best))
            print("route",len(data),sha256(data).hexdigest())
            check(folder,D,R)
            break
if __name__=='__main__':trial(*sys.argv[1:])
