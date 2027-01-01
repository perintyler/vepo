from pre592 import *
from q588 import domain
def admitted():
    p,C,J,ix,S,trans,P,M,B,A=domain()
    return set(B)
class Reach:
    def __init__(self,ix,H,table):
        self.reference=ix.reference
        self.loss=ix.loss
        self.tables=[(H,table)]+clean()[1:]
        self.terms={}
        for L,T in self.tables:
            q=coverage(T)
            assert all(d>0 for d in q.values())
            for s,d in q.items():
                self.terms[frozenset(L[i] for i in bits(s))]=d
    def model(self,D):
        v=self.loss
        z=0
        for H,T in self.tables:
            d,m=T[sum(1<<k for k,j in enumerate(H) if j in D)]
            v+=d
            z^=m
        return v,assignment(self.reference,z)
def compact(p,C,J,A,rows,ix,w):
    T,W,b=price(p)
    owned={}
    select=[]
    live=set()
    x=ix.reference
    for k,(H,tab) in enumerate(ix.tables):
        live.update(H)
        choices=[]
        maxset=defaultdict(int)
        for s,a in tab.items():maxset[a]|=s
        assert all(tab[mask]==a for a,mask in maxset.items())
        for mask in maxset.values():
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


def reach():
    H,table=six()
    p,C,J,old,A,rows=data()
    cut={pay+i for i in check_lower(p,H,A,rows)}
    ix=Reach(old,H,table)
    _,R,_,_,G,_,_=cached()
    J=sorted(set(J)|set(H))
    D=sorted(j for j in G if R[1].target[j] and j not in J)
    rows=rows+[(-2209,)]
    w=Work()
    AA,K,owned,select=compact(p,C,J,A,rows,ix,w)
    prior=set()
    n=len(D)
    full=(1<<n)-1
    z=signed(p,D,A,rows,w)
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

    S={D[i] for i in bits(valid)}
    assert not fails(L,valid,w)
    print('domain',len(S)+len(J),len(S),dict(w))
    law=Counter()
    for g,d in ix.terms.items():
        law[g|{j for j in S if trans[j]&g}]+=d
    _,W,b=price(p)
    for i in bits(join(P[j] for j in S)):
        law[frozenset(j for j in S if P[j]>>i&1)]+=W[i]
    print('terms',len(law),sum(map(len,law)),min(law.values())>0)
    return p,C,J,ix,S,trans,P,M,set(J)|S,law
if __name__=='__main__':
    new=reach()
    prior=admitted()
    print('missing',sorted(prior-new[-2]),'extra',sorted(new[-2]-prior))
    p,C,J,ix,S,trans,P,M,B,A=new
    verify(p,ix,C,P,M,S,J,Work())
