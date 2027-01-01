from fold583 import *
baseflag=20000
def local(p,C,J,A,rows,ix,w):
    T,W,b=price(p)
    owned={}
    select=[]
    live=set()
    x=ix.reference
    for k,B in enumerate(ix.blocks):
        H=sorted({node[0] for node in B[1:]})
        live.update(H)
        choices=[]
        for mask in range(1<<len(H)):
            D={H[j] for j in bits(mask)}
            value,z=ix.model(D)
            z[TRUE]=True
            w.charge('local',len(T)+len(C))
            Bz=z|{pay+i:not all(satisfies(c,z) for c in P) for i,P in enumerate(T)}
            assert cost(p,Bz)==value and all(satisfies(c,Bz) for c in rows)
            U={j for j in A if A[j]!=Bz[j]}|{baseflag+j for j in D}
            for i in U:assert owned.setdefault(i,k)==k
            choices.append(U)
        select.append(choices)
    K=rows.copy()
    AA=A|{baseflag+j:False for j in live}
    for j in J:
        prefix=(-baseflag-j,) if j in live else ()
        K.extend(prefix+(i,) for i in p.chunks[j][2:4])
    projected=project(K,AA,owned,select,w)
    assert all(c and satisfies(c,AA) for c in projected)
    return owned,projected
def project(rows,A,owned,select,w):
    out=[]
    for c in rows:
        groups=defaultdict(list)
        for t in c:
            if abs(t) in owned:groups[owned[abs(t)]].append(t)
        for k,L in groups.items():
            w.charge('test',len(L)*len(select[k]))
            if all(any((A[abs(t)]^(abs(t) in change))==(t>0) for t in L) for change in select[k]):break
        else:out.append(tuple(t for t in c if abs(t) not in owned))
    return out
def compatible(p,D,P,M,A,owned,projected,Q,w):
    cut=sum(1<<i for i in Q)
    used=sum(1<<i for i in owned if i<pay)
    valid=[j for j in sorted(D) if not P[j]&cut and not M[j]&used]
    changes=defaultdict(int)
    K=list(projected)
    aa=dict(A)
    for i,j in enumerate(valid):
        for m in bits(P[j]):changes[pay+m]|=1<<i
        for m in bits(M[j]):changes[m]|=1<<i
        flag=TRUE+1+j
        aa[flag]=False
        changes[flag]=1<<i
        # A selected demand can coexist with every base choice.
        for t in p.chunks[j][2:4]:
            if abs(t) in owned:K.append((-flag,))
            else:K.append((-flag,t))
    assert not owned.keys()&changes.keys()
    L=obstacles(K,aa,changes)
    e=(1<<len(valid))-1
    out=[]
    for order in [list(range(len(valid))),list(reversed(range(len(valid))))]:
        S=greedy(L,e,order,w)
        assert not fails(L,S,w)
        chosen={valid[i] for i in bits(S)}
        out.append(chosen)
        a=Image({j:P[j] for j in chosen},w)
        print('select',len(chosen),len(a.free),a.size,24576*a.size,log2(24576*a.size))
    print('filter',len(D),len(valid),len(L),len(out[0]^out[1]))
    return out[0]
def verify(p,ix,C,P,M,S,B,w):
    _,W,b=price(p)
    paid=join(P[j] for j in S)
    patch=join(M[j] for j in S)
    u,x=ix.model(B)
    a=assignment(x,patch)
    assert all(satisfies(c,a) for c in C)
    z=labels(p.chunks,a)
    assert all(z[j] for j in S|set(B))
    expected=u+sum(W[i] for i in bits(paid))
    assert cost(p,a)==expected
    print('direct',len(S)+len(B),expected/p.a.total,paid.bit_count(),patch.bit_count())
def main():
    p,R,C,J,H,ix=load()
    print('cache',json.dumps([p.chunks,p.a.total,p.mapping,sorted(ix.reference),C,J,sorted(H),[r.target for r in R]],separators=(',',':')))
    A,rows,G=theory(p,C,ix)
    w=Work()
    O,Y=local(p,C,J,A,rows,ix,w)
    Q={i for D,P in cores() for i in P}
    assert all(i-pay in Q for i in O if pay<=i<baseflag)
    print('projected',len(Y),len(O),len(Q))
    for tag,P,M in domains():
        if 'disjoint' not in tag:continue
        print('case',tag)
        S=compatible(p,P,P,M,A,O,Y,Q,w)
        verify(p,ix,C,P,M,S,J,w)
        print('json',json.dumps([tag,sorted(S)]))
    print(dict(w))
if __name__=='__main__':main()
