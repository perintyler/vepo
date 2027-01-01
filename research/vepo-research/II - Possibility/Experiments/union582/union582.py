from cas581 import *
def forced(p,D,A,rows,w):
    E=[]
    initial=defaultdict(int)
    full=(1<<len(D))-1
    initial[TRUE]=full
    for i,j in enumerate(D):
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
    return {i:z[-i if b else i] for i,b in A.items() if z[-i if b else i]}

def obstacles(rows,A,F):
    out=set()
    for c in rows:
        true=[]
        forbid=0
        for t in c:
            b=F.get(abs(t),0)
            if A[abs(t)]==(t>0):
                if not b:break
                true.append(b)
            else:forbid|=b
        else:
            item=tuple(sorted({b&~forbid for b in true}))
            assert item
            if 0 not in item:out.add(item)
    return sorted(out)
def fails(L,U,w):
    w.charge('bad_rows',len(L))
    return any(all(s&U for s in item) for item in L)
def greedy(L,eligible,order,w):
    S=0
    for j in order:
        b=1<<j
        if eligible&b and not fails(L,S|b,w):S|=b
    return S
def private(F,S):
    rows={v&S for i,v in F.items() if pay<=i<TRUE and v&S}
    return sum(s for s in rows if s.bit_count()==1)
def analyze(p,D,A,rows,G,w):
    D=sorted(D)
    F=forced(p,D,A,rows,w)
    B=set.union(*G)
    assert not any(A[i] for i in F if pay<=i<TRUE)
    blocked=0
    for i in B:blocked|=F.get(i,0)
    inp=1<<len(D)
    extra=[(-(TRUE+1+k),t) for k,j in enumerate(D) for t in p.chunks[j][2:4]]
    AA=A|{TRUE+1+k:False for k in range(len(D))}
    FF=F|{TRUE+1+k:1<<k for k in range(len(D))}
    L=obstacles(rows+extra,AA,FF)
    voters={i for i in F if pay<=i<TRUE}
    live=sum(1<<i for i,j in enumerate(D) if seed(p,[j],A))
    eligible=sum(1<<i for i in range(len(D)) if not fails(L,1<<i,w))&~blocked
    assert eligible|live==inp-1
    print('trigger',len(D),live.bit_count(),len(F)-len(voters),len(voters),blocked.bit_count(),len(L),eligible.bit_count(),(eligible&live).bit_count())
    out=[]
    for order in [list(range(len(D))),list(reversed(range(len(D))))]:
        S=greedy(L,eligible,order,w)
        assert not fails(L,S,w)
        active={j for j,v in F.items() if S&v}
        x={i:b^(i in active) for i,b in A.items()}
        assert all(satisfies(c,x) for c in rows)
        l=labels(p.chunks,x)
        assert all(l[D[i]] for i in bits(S))
        _,W,b=price(p)
        d=sum(W[i-pay] for i in voters&active)
        assert cost(p,x)==cost(p,A)+d
        key=private(F,S)
        print('union',S.bit_count(),(S&live).bit_count(),len(active-voters),len(active&voters),key.bit_count(),d/p.a.total)
        out.append(S)
    return D,F,L,eligible,out
def main():
    p,R,C,J,H,ix=load()
    A,rows,G=theory(p,C,ix)
    for name,D in cases(R,J,H):
        if name.endswith(' all'):continue
        w=Work()
        print('case',name)
        K,F,L,e,S=analyze(p,D,A,rows,G,w)
        print('work',dict(w))
        print('json',json.dumps([name,K,F,L,e,S]))
if __name__=='__main__':main()
