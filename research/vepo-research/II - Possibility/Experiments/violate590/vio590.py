from q588 import *
from itertools import combinations
def uppers():
    p,C,J,ix,S,trans,P,M,B,law=domain()
    _,R,_,_,H,_,_=cached()
    D=sorted(j for j in H if R[1].target[j])
    A,rows,G=theory(p,C,ix)
    w=Work()
    F=forced(p,D,A,rows,w)
    upper={}
    for i,j in enumerate(D):
        if j in B:
            if j in S:
                x=assignment(ix.model(trans[j])[1],M[j])
            else:x=ix.model([j])[1]
        else:
            x=assignment(ix.reference,sum(1<<h for h,m in F.items() if h<pay and m>>i&1))
        w.charge('upper',len(p.chunks)+len(C))
        if not all(satisfies(c,x) for c in C):
            assert j not in B
            continue
        assert labels(p.chunks,x)[j]
        upper[j]=(cost(p,x)-ix.loss,x)
    print('upper',len(upper),dict(w))
    return p,C,J,ix,S,trans,P,M,B,A,rows,D,upper
def pairup(p,tests,A,rows,w):
    E=[]
    initial=defaultdict(int)
    full=(1<<len(tests))-1
    initial[TRUE]=full
    for i,test in enumerate(tests):
        for j in test:
            for t in p.chunks[j][2:4]:initial[t]|=1<<i
    for row in rows:
        if TRUE in row:continue
        L=set(row)-{-TRUE}
        w.charge('pairs',len(L)**2)
        if len(L)==1:initial[next(iter(L))]=full
        else:
            for t in sorted(L):E.append(({-i for i in L-{t}},{t}))
    z=parallel(E,initial,{},len(tests),w)
    assert all(not z[j]&z[-j] for j in A)
    payments=[0]*len(tests)
    for i in A:
        if pay<=i<TRUE and z[i]:
            w.charge('marks',z[i].bit_count())
            for j in bits(z[i]):payments[j]|=1<<(i-pay)
    return payments
def paircheck(p,C,J,ix,S,trans,P,M,B,A,rows,D,upper):
    T,W,b=price(p)
    Q=[P for E,P in cores() if not E]
    w=Work()
    relevant=join(1<<i for c in Q for i in c)
    @cache
    def rem(U):
        return hit([c for c in Q if not any(U>>i&1 for i in c)],W,w)[0]
    @cache
    def weight(U):
        w.charge('states2',1,400000)
        return sum(W[i] for i in bits(U))
    tests=[(j,k) for j,k in combinations(sorted(upper),2) if j not in B or k not in B]
    print('tests',len(tests))
    hits=[]
    for start in range(0,len(tests),2048):
        partial=tests[start:start+2048]
        costs=pairup(p,partial,A,rows,w)
        for (j,k),m in zip(partial,costs):
            lower=rem(m&relevant)+weight(m)+b
            gap=lower-ix.loss-upper[j][0]-upper[k][0]
            if gap>0:hits.append((gap,j,k,m))
        print('batch',start,len(hits),w['lanes'],w['links'])
    print('work',dict(w),rem.cache_info(),weight.cache_info())
    for gap,j,k,m in sorted(hits,reverse=True)[:8]:
        demand=[c for t in (j,k) for c in soft(*p.chunks[t][2:4],True)]
        fixed,_=simplify_units(rows+demand,w)
        assert all(i+pay in fixed for i in bits(m))
        print('proof',j,k,gap/p.a.total,upper[j][0]/p.a.total,upper[k][0]/p.a.total,sorted(bits(m)))
    print('json',json.dumps(hits))
if __name__=='__main__':paircheck(*uppers())
