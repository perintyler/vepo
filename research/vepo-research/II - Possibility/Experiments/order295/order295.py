from pack292 import *
from mod294 import parse,inputs,states,children,src
import re
base=Path(__file__).parent.parent
def options(p,n,b):
    if p=='crates/vepo-project/src/pnpm/mod.rs' and n=='platform':
        assert b'#[path = "linux.rs"]\npub(crate) mod platform;' in b
        return (str(Path(p).parent/'linux.rs'),)
    return children(p,n)
def audit(D,A):
    for d in [*D,A]:
        for p,b in sorted(d.items()):
            if src(p):
                for ln in b.splitlines():
                    if re.search(rb'#\s*\[\s*path\b|cfg_attr.*path\s*=',ln):
                        assert ln==b'#[path = "linux.rs"]' and p=='crates/vepo-project/src/pnpm/mod.rs'
def test(X,T):
    return sorted((p,n)for p,b in X.items()if b and src(p)for n in T[b]if sum(bool(X.get(q))for q in options(p,n,b))!=1)
def intervals(vals,ids):
    assert len(vals)==len(ids)+1
    for i,v in enumerate(vals):
        yield v,tuple(a for a in (ids[i-1]if i else 0,-ids[i]if i<len(ids)else 0)if a)
def clause(*args):
    row={-v for vs in args for v in vs}
    if any(-x in row for x in row):return None
    assert row and min(row)<0<max(row)
    return tuple(sorted(row))
def modules(D,A,T,ev):
    versions={}
    for p in sorted(set().union(*D)):
        vals=[d.get(p,b'')for d in D]
        if p in A:vals.insert(1,A[p])
        if p not in ev:assert vals[0]==vals[1];vals.pop()
        versions[p]=list(intervals(vals,ev.get(p,[])))
    C=set()
    for p,row in versions.items():
        if not src(p):continue
        for buf,g in row:
            if not buf:continue
            for n in T[buf]:
                opts=options(p,n,buf)
                for r in product(*(versions.get(q,[(b'',())])for q in opts)):
                    if sum(bool(b)for b,h in r)!=1:
                        c=clause(g,*(h for b,h in r))
                        if c:C.add(c)
    return C
def model(folder,w):
    R,D,A=inputs(folder)
    audit(D,A)
    T=parse(D,A)
    bad=[len(test(X,T))for X in states(R,D,A)]
    print("audit",bad)
    assert bad[0]==bad[-1]==0
    cuts,failed=bounds(D)
    path,B,C=compile_model(D,cuts,set(),True,w)
    pre=json.loads((base/'twice291'/'37.json').read_bytes())
    verify(path,C,pre,w)
    assert json.loads(json.dumps(recipe(D,B,path,list(filter(bool,pre)))))['partial']==R['partial']
    jobs={};event={};ev=defaultdict(list)
    for row in pre:
        for p in sorted({path[i]for i in row}):
            j=len(jobs)+1
            jobs[j]=p
            ev[R['paths'][p]].append(j)
            for i in row:
                if path[i]==p:event[i]=j
    lex={c for r in C if (c:=clause(tuple(-event[v]if v>0 else event[-v]for v in r)))}
    strict={(-b,a)for r in ev.values()for a,b in zip(r,r[1:])}
    extra=modules(D,A,T,ev)
    print("clauses",len(lex),len(strict),Counter(map(len,extra)),len(extra-lex))
    return R,D,A,T,jobs,strict,lex,extra
def lower(jobs,C,strict,w):
    H=propagate(jobs,sorted(C),w)
    L=scc(H)
    idx={v:k for k,row in enumerate(L)for v in row}
    bad=sorted(jobs[a]for b,a in strict if idx[a]==idx[-b])
    largest=max(({jobs[i]for i in row}for row in L),key=len)
    print("bound",len(largest),sorted(largest),"collapsed",bad)
    return len(largest),bad
def search(R,D,A,T,jobs,C,strict,w):
    k,bad=lower(jobs,C,strict,w)
    if k>8 or bad:return
    _,steps,val=solve(jobs,sorted(C),w)
    if val>8 or any(len({jobs[v]for v in row})!=len(row)for row in steps):
        print("inconclusive",val);return
    rng=Random(295)
    best=steps
    for j in range(120):
        P,L,rows=project292(jobs,sorted(C),steps,w,rng if j>=8 else None)
        Q=pack(P,L,rows,j%2,(j//2)%4,rng,w)
        verify(jobs,C,Q,w)
        if len(Q)<len(best):best=Q
        if len(best)==21:break
    X=dict(R,batches=[sorted(jobs[i]for i in row)for row in best])
    assert not any(test(S,T)for S in states(X,D,A))
    from verify292 import run
    run(sys.argv[1],X)
    print("solution",len(best),json.dumps(X['batches']))
if __name__=='__main__':
    w=Work()
    R,D,A,T,jobs,strict,lex,extra=model(sys.argv[1],w)
    lower(jobs,lex|strict,strict,w)
    search(R,D,A,T,jobs,lex|strict|extra,strict,w)
    print(w)
