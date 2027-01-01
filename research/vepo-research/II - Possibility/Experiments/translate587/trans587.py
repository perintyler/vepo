from lift586 import *

def signed(p,D,A,rows,w):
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
    return z

def expanded(p,C,J,A,rows,ix,w):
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
    return AA,K,owned,select

def conditions(K,A,owned,select,changes,allowed,n,w):
    full=(1<<n)-1
    out=set()
    for c in K:
        want=[]
        ban=0
        groups=defaultdict(list)
        for t in c:
            if abs(t) in owned:groups[owned[abs(t)]].append(t)
            elif A[abs(t)]==(t>0):want.append(changes.get(abs(t),0))
            else:ban|=changes.get(abs(t),0)
        active=full&~ban
        if any(not m&active for m in want):continue
        masks={active}
        for k,L in groups.items():
            w.charge('choice',len(L)*len(select[k]))
            bad=set()
            for S,r in zip(select[k],allowed[k]):
                if not any((A[abs(t)]^(abs(t) in S))==(t>0) for t in L):
                    bad.add(r)
            w.charge('pairs',len(bad)*len(masks),400000)
            masks={a&b for a in masks for b in bad if all(m&a&b for m in want)}
            if not masks:break
        for a in masks:
            assert want,c
            out.add(tuple(sorted({m&a for m in want})))
    return sorted(out)
def scan():
    p,R,C,J,H,ix0,picked=cached()
    ix=Certificate(json.loads(Path("research/possibility/retention_proof.json").read_text()),set(ix0.reference),C,p.chunks,p.a.total,Work())
    A,rows,G=theory(p,C,ix)
    D=sorted(j for j in H if R[1].target[j] and j not in J)
    prior=set(picked['new disjoint'])
    w=Work()
    AA,K,owned,select=expanded(p,C,J,A,rows,ix,w)
    n=len(D)
    full=(1<<n)-1
    z=signed(p,D,A,rows,w)
    cut={pay+i for h,P in cores() for i in P}
    changes={j:z[-j if b else j] for j,b in A.items() if j not in owned and j not in cut and z[-j if b else j]}
    for k,j in enumerate(D):
        h=TRUE+1+k
        AA[h]=False
        changes[h]=1<<k
        for t in p.chunks[j][2:4]:K.append((-h,t))
    old=[j for j in J if j+baseflag in owned]
    implied={j:z[r]&z[g] for j in old for r,g in [p.chunks[j][2:4]]}
    print('translation',[(j,q.bit_count()) for j,q in implied.items() if q])
    allowed=[[full&~join(implied[j] for j in old if owned[j+baseflag]==k and j+baseflag not in U) for U in choices] for k,choices in enumerate(select)]
    L=conditions(K,AA,owned,select,changes,allowed,n,w)
    P={j:sum(1<<(i-pay) for i,m in changes.items() if pay<=i<baseflag and m>>k&1) for k,j in enumerate(D)}
    M={j:sum(1<<i for i,m in changes.items() if i<pay and m>>k&1) for k,j in enumerate(D)}
    trans={j:{i for i,m in implied.items() if m>>k&1} for k,j in enumerate(D)}
    print('translated',sum(bool(v) for v in trans.values()),'old',sum(bool(trans[j]) for j in prior))
    valid=sum(1<<i for i in range(n) if not fails(L,1<<i,w))
    prev=sum(1<<i for i,j in enumerate(D) if j in prior)
    print('conditions',len(L),valid.bit_count(),(prev&~valid).bit_count(),fails(L,valid,w),dict(w))
    return p,C,J,ix,D,prior,trans,changes,L,P,M
def main():
    p,C,J,ix,D,prior,trans,changes,L,P,M=scan()
    w=Work()
    for order in [D,D[::-1]]:
        ranking=sorted(order,key=lambda j:j not in prior)
        u=greedy(L,(1<<len(D))-1,[D.index(j) for j in ranking],w)
        S={D[i] for i in bits(u)}
        assert prior<=S
        B={j for j in S if not trans[j]}
        a=Image({j:P[j] for j in B},w)
        print('result',len(S)+50,len(S-prior),len(B),sorted(S-prior))
        print('translated',[(j,sorted(trans[j])) for j in sorted(S) if trans[j]])
        print('lower',24576*a.size,log2(24576*a.size))
        for U,E in [(S,J),(S-prior,[]),({j for j in S if j%2},J[::2])]:
            Q=set(E).union(*(trans[j] for j in U))
            verify(p,ix,C,P,M,U,Q,w)
        print('json',json.dumps(sorted(S)))
    print(dict(w))
if __name__=='__main__':main()
