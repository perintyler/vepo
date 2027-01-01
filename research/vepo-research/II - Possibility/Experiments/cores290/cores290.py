from ties289 import *
from functools import lru_cache

def hitting(cores,w):
    @lru_cache(None)
    def solve0(rows):
        w.charge("hitting",1,50000)
        if not rows:return 0
        w.charge("branch",rows[0].bit_count()*len(rows))
        return min(((1<<j)|solve0(tuple(m for m in rows if not m>>j&1))for j in labels(rows[0])),key=lambda m:(m.bit_count(),m))
    if 0 in cores:raise ValueError("infeasible")
    return solve0(tuple(sorted(set(cores),key=lambda m:(m.bit_count(),m))))

def shrink(T,bad):
    assert bad(T)
    width=max(1,T.bit_count()//2)
    while True:
        L=list(labels(T))
        for j in range(0,len(L),width):
            x=sum(1<<i for i in L[j:j+width])
            if bad(T^x):T^=x
        if width==1:return T
        width=max(1,width//2)

def master(f,k,w):
    def bad(T):return f.eval(T)>k
    cores=[1<<p for p in labels(f.V)if bad(1<<p)]
    print("singles",list(labels(union(cores))))
    while True:
        omit=hitting(cores,w)
        T=f.V^omit
        if not bad(T):return omit,cores
        G={i:list(labels(T&f.next[i]))for i in labels(T)}
        found=False
        for row in scc(G):
            if len(row)<=1:continue
            X=sum(1<<i for i in row)
            if bad(X):
                C=shrink(X,bad)
                cores.append(C)
                found=True
                print("core",len(cores),omit.bit_count(),list(labels(C)),flush=True)
        assert found

def substitute(path,clauses,omit):
    rep={}
    grouped=defaultdict(list)
    for v,p in path.items():
        a=v if omit>>p&1 else rep.setdefault(p,v)
        grouped[a].append(v)
    relabel={v:k for k,V in grouped.items()for v in V}
    local=set()
    for c in clauses:
        z={(1 if i>0 else -1)*relabel[abs(i)]for i in c}
        if any(-i in z for i in z):continue
        assert min(z)<0<max(z)
        local.add(tuple(sorted(z)))
    return {a:path[a]for a in grouped},sorted(local),grouped

def lift(path,clauses,omit,w):
    sub,C,M=substitute(path,clauses,omit)
    stats,steps,v=solve(sub,C,w)
    Q=[[i for j in row for i in M[j]]for row in steps]
    print("lift",len(sub),len(C),stats[:2],v,len(steps),verify(path,clauses,Q,w))
    t=Counter(p for row in Q for p in set(path[i]for i in row))
    paid=sum(1<<p for p,v in t.items()if v>1)
    assert not paid&~omit
    print("actual",sum(t.values()),{p:t[p]for p in labels(paid)},w)
    return Q,v

if __name__=='__main__':
    path,clauses,lo,hi=real289(sys.argv[1:])
    w=Work()
    f=Tie(path,lo,w)
    x,cores=master(f,8,w)
    assert all(full(path,lo,C)[0]>8 for C in cores)
    assert full(path,lo,f.V^x)[0]<=8
    print("bound",x.bit_count(),list(labels(x)),len(cores),w,flush=True)
    Q,v=lift(path,clauses,x,Work())
    print("proof",sha256(json.dumps(Q).encode()).hexdigest())
