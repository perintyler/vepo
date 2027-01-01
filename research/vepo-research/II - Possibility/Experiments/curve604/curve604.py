from cost600 import *
from scalar_costs import Scalar
from affine_sweep import envelope
from fractions import Fraction
def setup():
    p,D,dag,b,Q,ix=read()
    s=Scalar(dag,Q,b,Work())
    assert len(s.nodes)==942
    data=Path(__file__).parent.parent/'branch598/proof.log'
    L,N,T=json.loads(data.read_text().splitlines()[-1][6:])
    assert L==D and N==list(map(list,dag.nodes))
    return p,D,dag,s,{j:u for j,u in T if j<pay}
def curve(s,W,w):
    H=[[(0,0,0,0)]]
    for j,l,h,d in s.nodes[1:]:
        lines=[(a,b+W[j],z|1<<j,m) for a,b,z,m in H[l]]
        lines.extend((a+d,b,z,m) for a,b,z,m in H[h])
        w.charge('merged',len(lines))
        starts,segments=envelope(lines)
        w.charge('retained',len(segments),400000)
        H.append(segments)
    return envelope(H[s.root])

def probe(s,W,t,w):
    a,b=t.numerator,t.denominator
    A=[(0,1,0,0)]
    w.charge('decisions',len(s.nodes)-1)
    for j,l,h,d in s.nodes[1:]:
        u,c,x,p=A[l]
        v,k,y,q=A[h]
        u+=a*W[j]
        v+=b*d
        x|=1<<j
        if u<v:A.append((u,c,x,p))
        elif u>v:A.append((v,k,y,q))
        else:A.append((v,c+k,y,p|q|(x^y)))
    return A[s.root]
def line(s,W,z):
    return s.evaluate(((1<<s.n)-1)^z)-s.base,sum(W[i] for i in bits(z))
def check(p,D,dag,X,s,W,t,w):
    v,c,z,m=probe(s,W,t,w)
    a,b=line(s,W,z)
    assert a*t.denominator+b*t.numerator==v
    V=[0,1]
    for j,l,h in dag.nodes[2:]:V.append(V[l] if z>>(j-1)&1 else V[h])
    y={j:bool(V[u]) for j,u in X.items()}
    assert cost(p,y)==s.base+a
    L=labels(p.chunks,y)
    assert all(L[j]!=bool(z>>i&1) for i,j in enumerate(D))
    w.charge('direct',len(p.chunks)*2+len(V))
    return c,m,z,a,b

def certified(s,W,starts,H,w):
    seen=set()
    def oracle(t):
        v,c,z,m=probe(s,W,t,w)
        return line(s,W,z)
    # Tiny positive tie-break favors the smallest omitted byte weight.
    low=oracle(Fraction(1,sum(W)+1))
    hi=oracle(Fraction(1+max(0,s.evaluate((1<<s.n)-1)-s.base)))
    def visit(f,g):
        seen.update([f,g])
        if f==g:return
        a,b=f
        c,d=g
        assert b>d
        t=Fraction(c-a,b-d)
        p,q=oracle(t)
        if p+t*q<a+t*b:
            visit(f,(p,q))
            visit((p,q),g)
    visit(low,hi)
    T,J=envelope([(a,b,0,0) for a,b in seen])
    assert starts==T and [r[:2] for r in H]==[r[:2] for r in J]
    return len(seen)

def main():
    p,D,dag,s,X=setup()
    W=[p.chunks[j][4] for j in D]
    w=Work()
    starts,H=curve(s,W,w)
    print('pieces',len(H),dict(w))
    k=Work()
    print('oracle',certified(s,W,starts,H,k),dict(k))
    ties=Counter()
    interiors=Counter()
    prev=None
    rev=[]
    for i,(t,(a,b,z,m)) in enumerate(zip(starts,H)):
        q=(t+starts[i+1])/2 if i+1<len(H) else t+1
        c,d,x,r,v=check(p,D,dag,X,s,W,q,w)
        assert m==d and (r,v)==(a,b)
        interiors[c]+=1
        if i==0 or i+1==len(H):
            print('endpoint',i,float(t/p.a.total),len(D)-z.bit_count(),sum(W)-b,(s.base+a)/p.a.total)
        if prev is not None:
            c,e,y,r,v=check(p,D,dag,X,s,W,t,w)
            assert c>=2 and r+t*v==a+t*b
            ties[c]+=1
            l,n=prev
            drop=z&~l
            firm=drop&~(n|m)
            gain=l&~z
            if drop:rev.append((i,float(t/p.a.total),[D[j] for j in bits(drop)],[D[j] for j in bits(firm)],[D[j] for j in bits(gain)]))
        prev=z,m
    print('ties',sorted(ties.items()),'open',sorted(interiors.items()))
    print('reversals',len(rev),rev[:10])
    print('work',dict(w))
if __name__=='__main__':main()
