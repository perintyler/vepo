from functools import cache
from combine584 import *
from types import SimpleNamespace
def cached():
    path=Path(__file__).parent.parent/'compose584/main.log'
    assert sha256(path.read_bytes()).hexdigest()=='ea13779500f8e51c7fee7b9abc689756d74d1d2362313045015527e3d615aa68'
    raw=path.read_text().splitlines()
    K,n,m,X,C,J,H,R=json.loads(raw[0][6:])
    C=list(map(tuple,C))
    K=list(map(tuple,K))
    p=SimpleNamespace(chunks=K,a=SimpleNamespace(total=n),mapping=m)
    R=[SimpleNamespace(target=t) for t in R]
    assert digest([m,C,J])=="31529a3336f181e21de3d5e05cb4e44aa625df39bb410845a9db756592666f95"
    doc=json.loads(Path("research/possibility/retention_proof.json").read_text())
    assert doc['requests']==J
    z=int(doc['reference'],16)
    x={i:bool(z>>i&1) for i in X}
    ix=SimpleNamespace(reference=x,loss=cost(p,x))
    picked=dict(json.loads(line[5:]) for line in raw if line.startswith('json '))
    return p,R,C,J,set(H),ix,picked
def prep():
    p,R,C,J,H,ix,picked=cached()
    A,rows,G=theory(p,C,ix)
    D=sorted(j for j in H if R[1].target[j])
    V=set(J)|set(picked['new disjoint'])
    assert len(V)==408 and V<=set(D)
    w=Work()
    F=forced(p,D,A,rows,w)
    print('forcing',dict(w))
    return p,C,J,ix,D,V,A,rows,G,F
def assess(p,C,J,ix,D,V,A,rows,G,F):
    T,W,b=price(p)
    Q=[P for E,P in cores() if not E]
    w=Work()
    anchor=ix.loss-b
    assert hit(Q,W,w)[0]==anchor
    @cache
    def rest(P):
        return hit([row for row in Q if not any(P>>j&1 for j in row)],W,w)[0]
    scope=sum(1<<i for i in set(j for row in Q for j in row))
    paid={i-pay for i in A if pay<=i<TRUE and A[i]}
    P={j:sum(1<<(h-pay) for h,U in F.items() if h>=pay and U>>i&1) for i,j in enumerate(D)}
    M={j:sum(1<<h for h,U in F.items() if h<pay and U>>i&1) for i,j in enumerate(D)}
    counts=Counter()
    misses=Counter()
    result=defaultdict(list)
    for j in D:
        a=assignment(ix.reference,M[j])
        loss=sum(W[i] for i in bits(P[j]))
        lower=b+loss+rest(P[j]&scope)
        hard=[i for i,c in enumerate(C) if not satisfies(c,a)]
        w.charge('checks',len(C)+len(T)+len(p.chunks))
        actual=cost(p,a)
        y=a|{TRUE:True}
        new={i for i,t in enumerate(T) if not all(satisfies(c,y) for c in t)}
        assert set(bits(P[j]))<=new
        if hard:tag='hard'
        elif lower==actual:
            tag='stable' if rest(P[j]&scope)==anchor else 'switch'
        else:
            assert lower<actual
            tag='gap'
        k='base' if j in J else 'product' if j in V else 'outside'
        tag2='kept' if M[j]==0 else tag
        counts[k,tag2]+=1
        if k=='outside':
            result[tag2].append(j)
            misses[tag2,len(hard),len(paid-new),len(new-paid-set(bits(P[j])))]+=1
    print('classes',counts)
    print('detail',misses.most_common(20))
    for t,L in result.items():print(t,L)
    F1=F|{TRUE+1+i:1<<i for i in range(len(D))}
    AA=A|{TRUE+1+i:False for i in range(len(D))}
    L=obstacles(rows+[(-TRUE-1-i,t) for i,j in enumerate(D) for t in p.chunks[j][2:4]],AA,F1)
    print('obstacles',len(L))
    for order in [D,D[::-1],sorted(D,key=lambda j:j not in V)]:
        S=U=0
        for j in order:
            i=D.index(j)
            if fails(L,S|1<<i,w):continue
            merged=U|(P[j]&scope)
            if rest(merged)==anchor:
                S|=1<<i
                U=merged
        assert not fails(L,S,w)
        picked={D[i] for i in bits(S)}
        a=Image({j:P[j] for j in picked},w)
        m=join(M[j] for j in picked)
        x=assignment(ix.reference,m)
        z=labels(p.chunks,x)
        assert all(satisfies(c,x) for c in C) and all(z[j] for j in picked)
        assert cost(p,x)==ix.loss+sum(W[i] for i in bits(join(P[j] for j in picked)))
        print('greedy',len(picked),len(picked-V),U.bit_count(),a.size,log2(a.size))
    for group in sorted(G,key=len,reverse=True):
        L={F.get(j,0) for j in group}-{0}
        if not L:continue
        print('payer',len(group),len(L),join(L).bit_count())
    print(rest.cache_info(),dict(w))
if __name__=='__main__':assess(*prep())
