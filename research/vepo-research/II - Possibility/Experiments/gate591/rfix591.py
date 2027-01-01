from vio590 import *
from q588 import coverage
def multi(p,D,A,rows,w):
    E=[]
    initial=defaultdict(int)
    full=(1<<len(D))-1
    initial[TRUE]=full
    for i,S in enumerate(D):
        for j in S:
            for t in p.chunks[j][2:4]:initial[t]|=1<<i
    for row in rows:
        if TRUE in row:continue
        L=set(row)-{-TRUE}
        w.charge('pairs',len(L)**2)
        if len(L)==1:initial[next(iter(L))]=full
        else:
            for t in sorted(L):E.append(({-i for i in L-{t}},{t}))
    z=parallel(E,initial,{},len(D),w)
    assert all(not z[j]&z[-j] for j in A)
    return z


def data():
    p,R,C,J,H,_,_=cached()
    cert=json.loads(Path('research/possibility/retention_proof.json').read_text())
    X={abs(i) for c in C for i in c}|{abs(i) for _,_,r,g,b,v in p.chunks for i in (r,g)}-{TRUE}
    _,_,_,_,_,old,_=cached()
    ix=Certificate(cert,set(old.reference),C,p.chunks,p.a.total,Work())
    assert not ix.reference[2209]
    A,rows,G=theory(p,C,ix)
    return p,C,J,ix,A,rows
def lower(Q,W,w):
    @cache
    def solve(R):return hit(R,W,w)
    groups=linked(Q)
    def query(D,P):
        loss=sum(W[i] for i in P)
        paid=set(P)
        ways=1
        for L,H,F in groups:
            R=tuple(row for need,row in L if need<=D and P.isdisjoint(row))
            a,n,chosen=solve(R)
            paid.update(chosen)
            loss+=a
            ways*=n
        return loss,paid,ways
    return query,solve
def study(extra):
    p,C,J,ix,A,rows=data()
    H=clean()[0][0]
    L=H+extra
    tests=[{j for i,j in enumerate(L) if mask>>i&1} for mask in range(1<<len(L))]
    w=Work()
    z=multi(p,tests,A,rows+[(-2209,)],w)
    T,W,b=price(p)
    query,solve=lower(cores(),W,w)
    sub={}
    for literal,m in z.items():
        if m:sub[literal]=m
    memo={}
    stages=Work()
    counts=Counter()
    focus=Counter()
    out={}
    missing=Counter()
    for i,D in enumerate(tests):
        P=frozenset(t-pay for t,m in sub.items() if pay<=t<TRUE and m>>i&1)
        dv,paid,k=query(D,P)
        old,mask=ix.query(D&set(J))
        changed={abs(t):t>0 for t,m in sub.items() if abs(t)<pay and m>>i&1}
        w.charge('extract',len(sub)*2)
        key=mask,tuple(sorted(changed.items())),tuple(sorted(paid))
        if key not in memo:
            x=assignment(ix.reference,mask)|changed
            w.charge('check',len(C)+len(p.chunks))
            c=cost(p,x)
            hard=[j for j,r in enumerate(C) if not satisfies(r,x)]
            if hard or c!=b+dv:
                K=C+[(-2209,)]+[(t,) for j in D for t in p.chunks[j][2:4] if t!=TRUE]
                Y=K+[r for j,item in enumerate(T) if j not in paid for r in item]
                proof=simplify_units(Y,stages)
                if proof:
                    pins,R=proof
                    y=x|{abs(t):t>0 for t in pins}
                    augmented=y|{TRUE:True}
                    if all(satisfies(r,augmented) for r in Y):
                        counts['pinned']+=1
                    else:
                        fixed,I=extensions(set(x),K,T,paid,stages)
                        counts['extended' if I[0] else 'empty']+=1
                        y=fixed|address(I,0,stages) if I[0] else None
                    if y:
                        focus[tuple(sorted(j for j in x if x[j]!=y[j]))]+=1
                        assert cost(p,y)==b+dv and all(satisfies(r,y) for r in K)
                        c,hard,x=b+dv,[],y
                else:counts['conflict']+=1
            memo[key]=c,hard,sum(1<<j for j in x if x[j]!=ix.reference[j])
        c,hard,m=memo[key]
        target=b+dv
        if not hard:
            assert c>=target
            if c==target:
                solution=assignment(ix.reference,m)
                live=labels(p.chunks,solution)
                assert not solution[2209] and all(live[j] for j in D)
                w.charge('validate',len(p.chunks))
                out[i]=(target-ix.loss,m)
                continue
        error=(len(hard),k,round((c-target)/p.a.total,7))
        if error not in missing and len(missing)<10:print('example',sorted(D),error,hard[:8])
        missing[error]+=1
    print('repair',counts,focus.most_common(6),dict(stages))
    print('results',len(tests),len(out),len(memo),missing.most_common(10),solve.cache_info(),dict(w))
    if len(out)==len(tests):
        q=coverage(out)
        print('spectrum',len(q),sum(d<0 for d in q.values()))
        for s,d in q.items():
            if s>=256 or d<0:print([L[i] for i in bits(s)],d/p.a.total)
        print('json',json.dumps(out))
if __name__=='__main__':study([1591,1601,1605])
