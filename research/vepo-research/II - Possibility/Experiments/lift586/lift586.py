from resfix585 import *
from retention_proof import Certificate
def check_rows(p,D,P,M,A,owned,projected,Q,w):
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

    return valid,L

def prepare():
    p,C,J,_,D,V,A,rows,G,F=prep()
    doc=json.loads(Path("research/possibility/retention_proof.json").read_text())
    w=Work()
    ix=Certificate(doc,set(_.reference),C,p.chunks,p.a.total,w)
    assert ix.reference==_.reference
    print('original certificate',dict(w))
    w=Work()
    O,Y=local(p,C,J,A,rows,ix,w)
    P={j:sum(1<<(h-pay) for h,U in F.items() if h>=pay and U>>i&1) for i,j in enumerate(D) if j not in J}
    M={j:sum(1<<h for h,U in F.items() if h<pay and U>>i&1) for i,j in enumerate(D) if j not in J}
    valid,L=check_rows(p,P,P,M,A,O,Y,{i-pay for i in O if pay<=i<baseflag},w)
    print('projection',len(P),len(valid),len(L),dict(w))
    return p,C,J,ix,D,V,A,rows,G,F,O,Y,P,M,valid,L
def oracle(Q,W,w):
    mult=[]
    @cache
    def evaluate(R):
        return hit(R,W,w)[0]
    for block,D,H in linked(Q):
        masks=[(need,P,sum(1<<i for i in P)) for need,P in block]
        dom=sorted(D)
        assert len(dom)<=8
        R=set()
        for k in range(1<<len(dom)):
            S={dom[i] for i in bits(k)}
            R.add(tuple(sorted((P,m) for need,P,m in masks if need<=S)))
        mult.append((sum(1<<i for i in H),sorted(R,key=lambda a:(len(a),a))))
    @cache
    def robust(i,P):
        for R in mult[i][1]:
            active=tuple(h for h,m in R)
            reduced=tuple(h for h,m in R if not m&P)
            if reduced!=active and evaluate(reduced)!=evaluate(active):return False
        return True
    def test(P):
        return all(not h&P or robust(i,h&P) for i,(h,R) in enumerate(mult))
    return test,evaluate,robust
def main():
    p,C,J,ix,D,V,A,rows,G,F,O,Y,P,M,valid,L=prepare()
    _,W,b=price(p)
    Q=cores()
    w=Work()
    test,evaluate,robust=oracle(Q,W,w)
    prior=V-set(J)
    assert prior<=set(valid)
    ok=[j for i,j in enumerate(valid) if not fails(L,1<<i,w)]
    print('upper',len(ok),len(set(valid)-set(ok)),fails(L,sum(1<<valid.index(j) for j in ok),w),test(join(P[j] for j in ok)),dict(w))
    eligible=[j for j in ok if test(P[j])]
    print('individual',len(eligible),set(ok)-set(eligible),dict(w))
    for order in [eligible,eligible[::-1]]:
        S=set(prior)
        for j in order:
            if j in S:continue
            if fails(L,sum(1<<valid.index(k) for k in S|{j}),w):continue
            U=join(P[k] for k in S|{j})
            if test(U):S.add(j)
        assert test(join(P[k] for k in S))
        a=Image({j:P[j] for j in S},w)
        print('choice',len(S)+50,len(S-prior),len(a.free),a.size*24576,log2(a.size*24576))
        print('added',sorted(S-prior))
        verify(p,ix,C,P,M,S,J,w)
        for z in (0,1):verify(p,ix,C,P,M,{j for j in S if j%2==z},J[1-z::2],w)
        print('json',json.dumps(sorted(S)))
    print(evaluate.cache_info(),robust.cache_info(),dict(w))
if __name__=='__main__':main()
