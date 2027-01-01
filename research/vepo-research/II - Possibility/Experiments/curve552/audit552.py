from memo552 import *
def read():
    p=Path(__file__).with_name("memo.log")
    assert sha256(p.read_bytes()).hexdigest()=='9d6594f32683824ebdde3289de34b159fc7a85bc68db29581c34728d81f263a2'
    L,Q=json.loads(p.read_text().splitlines()[-2][5:])
    return [(Fraction(t),a,b,z) for t,a,b,z in L],Q

def main():
    a,F,C,D,X=begin()
    d,x=D[1],X[1]
    N=a.total
    L,Q=read()
    target=[presence(d,r,g) for _,_,r,g,_,_ in F]
    cost=[(b*(2*v-N if h else N-2*v),b) for (*_,b,v),h in zip(F,target)]
    raw={Fraction(-u,N*b) for u,b in cost if u<0}
    actual={t for t,v,b,z in L[1:]}
    print('cross',len(raw),len(actual),len(raw&actual))
    print('groups',sorted(Counter((s[3]^t[3]).bit_count() for s,t in zip(L,L[1:])).items()))
    print('clauses',Counter(s.bit_count() for s,m in Q),Counter((s.bit_count(),m.bit_count()) for s,m in Q))
    print('breaks',[(str(t),sum(v<=t for v in actual)) for t in [Fraction(1,10**k) for k in [70,40,20,10,5,3,2,1,0]]])
    assert L[-1][2:]==(0,0)
    assert L[0][3]==sum(1<<j for j,(_,_,r,g,b,v) in enumerate(F) if target[j]!=presence(x,r,g))
    w=Work()
    for s,m in Q:
        R=C.copy()
        for j in bits(s):
            p,t,r,g,b,v=F[j]
            R.extend(soft(r,g,target[j]^bool(m>>j&1)))
        assert simplify_units(R,w) is None
    base=objective(F,N,d)
    for j,(t,u,b,z) in enumerate(L):
        assert u==base+sum(cost[i][0] for i in bits(z)) and b==sum(cost[i][1] for i in bits(z))
        assert not any(z&s==m for s,m in Q)
        if j:
            h,v,c,y=L[j-1]
            assert t>h and u+t*N*b==v+t*N*c and c>b and not z&~y
        if j in {0,1,len(L)//2,len(L)-2,len(L)-1}:
            model=validate(C,F,target,z,w)
            assert isinstance(model,dict)
            image=build(a,model)
            assert objective(F,N,model)==u and dist(F,model,d)==b
            print('sample',j,b,fingerprint(image),check(variants(a),PATH,image))
    print('verification',dict(w))
if __name__=='__main__':main()
