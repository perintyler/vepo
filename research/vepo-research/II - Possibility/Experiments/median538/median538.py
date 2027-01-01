from inspect538 import *

def certificate(N,M,C,ignored):
    penalty={i:abs(N-2*k) if i not in ignored else 0 for i,k in M.items()}
    choice={i:(v*2>N) for i,v in M.items()}
    pack=[]
    used=set()
    lower=0
    for c in C:
        scope=set(map(abs,c))
        if used&scope or any(choice[abs(i)]==(i>0) for i in c):continue
        p=min(penalty[i] for i in scope)
        if not p:continue
        lower+=p
        pack.append(tuple(sorted(i for i in scope if penalty[i]==p)))
        used.update(scope)
    return lower,pack

def solve(N,M,L,ignored,w):
    base=sum(min(k,N-k) for i,k in M.items() if i not in ignored)
    bounds=[certificate(N,M,constraints(l),ignored) for l in L]
    target=min(v for v,_ in bounds)
    count=0
    witness=None
    for j,(v,clauses) in enumerate(bounds):
        if v!=target:continue
        assert all(len(c)==1 for c in clauses)
        change={c[0] for c in clauses}
        x={i:(k*2>N)^(i in change) for i,k in M.items() if i not in ignored and k*2!=N}
        Y=set(M)-x.keys()
        G={i:set() for i in Y}
        R=set()
        for c in constraints(L[j]):
            if any(x.get(abs(i))==(i>0) for i in c):continue
            r=tuple(i for i in c if abs(i) in Y)
            assert r
            R.add(r)
            B=set(map(abs,r))
            for i in B:G[i].update(B-{i})
        order,_=min_fill(G,w)
        I=compile_index(set(Y),sorted(R),order,w)
        count+=I[0]
        if I[0] and witness is None:
            x.update(address(I,0,w))
            assert all(any(x[abs(i)]==(i>0) for i in c) for c in constraints(L[j]))
            assert sum(N-k if x[i] else k for i,k in M.items() if i not in ignored)==base+target
            witness=x
    assert witness
    return base,target,count,witness,bounds

def main():
    N,M,L=load()
    w=Work()
    for ignored in [set(),{i for i in M if i>2182}]:
        base,target,count,x,bounds=solve(N,M,L,ignored,w)
        print('bounds',len(ignored),sorted((z/N,j) for j,(z,Q) in enumerate(bounds))[:3])
        print('minimum',base/N,target/N,(base+target)/N,count)
        print('changes',[i for i in sorted(M) if M[i]*2!=N and x[i]!=(M[i]*2>N)])
        print('selected',sum(x.values()))
    print(dict(w))
if __name__=='__main__':main()
