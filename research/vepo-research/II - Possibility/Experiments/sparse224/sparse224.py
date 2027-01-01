from linear223 import *
def solve(p,L,J,seed,w):
    if not all(L):return "constant",L.index(0)
    seq=[closure(p,t)for t in L]
    coords=[b.bit_length()for b in bits(J)]
    S=seed
    for i in range(200):
        w.charge("rounds",1,200)
        F=[[s]+[s*int(bool(x>>(k-1)&1))for k in coords]for s,x in S]
        w.charge("lp_input",len(F)*(len(coords)+2))
        M=np.array([[-a for a in r]+[1]for r in F],dtype=float)
        r=lp([0]*(len(coords)+1)+[-1],A_ub=M,b_ub=np.zeros(len(F)),bounds=[(-len(coords)-1,len(coords)+1)]+[(-1,1)]*len(coords)+[(0,1)])
        w.charge("iterations",r.nit)
        if r.x[-1]<1e-9:return "no",infeasible(S,F,w)
        W=[0]*(p.n+1)
        for j,a in zip([0]+coords,r.x[:-1]):W[j]=round(a*1e8)
        v=[oracle(p,t,h,s,W,w)for t,h,s in zip(L,seq,(1,-1))]
        if i%10==0:print("round",i,len(S),r.x[-1],min(v)[0],flush=True)
        if min(v)[0]>0:
            for k in range(28):
                small=[round(x*(2**k)/1e8)for x in W]
                if all(oracle(p,t,h,s,small,w)[0]>0 for t,h,s in zip(L,seq,(1,-1))):
                    W=small
                    break
            m=reduce(gcd,W)
            return "yes",[a//m for a in W]
        for (score,x),s in zip(v,(1,-1)):
            if score<=0:
                assert (s,x)not in S
                S.append((s,x))
    raise OverflowError("rounds")


def create():
    for (t,n,g,R,C),(tag,(J,cert))in zip(fixtures(),saved(),strict=True):
        assert t==tag
        if t=='604':return Model(n,g,R,Work()),R,cert

def learn(A,R,cert,w):
    needed={D for D,Z in cert}
    examples=list(dict.fromkeys((s,x)for D,Z in cert for s,x in zip((1,-1),Z)))
    for line in (Path(__file__).parent.parent/'linear223'/'verify.log').read_text().splitlines():
        if line.startswith("lift "):
            rows=json.loads(line.split(' ',2)[2])
            D=sum(1<<i for i,p in enumerate(A.labels)if sum(a for a,b in rows if b&p))
            if D not in needed:
                print("cut",D,json.dumps(rows,separators=(',',':')),flush=True)
                needed.add(D)
            for a,b in rows:
                s=int(a>0)*2-1
                x=A.hit(b)
                if (s,x)not in examples:examples.append((s,x))
    while True:
        J=transversal(needed,w)
        print("support",J,J.bit_count(),len(examples),flush=True)
        st,r=solve(A.d,A.loss,J,examples,w)
        if st=='yes':
            print("yes",J,json.dumps(r,separators=(',',':')),flush=True)
            return
        assert st=='no'
        rows=[(s*a,A.batch(x))for (s,x),a in r]
        assert not sum(a for a,b in rows)
        D=sum(1<<i for i,p in enumerate(A.labels)if sum(a for a,b in rows if b&p))
        assert D and not D&J
        print("cut",D,json.dumps(rows,separators=(',',':')),flush=True)
        needed.add(D)
if __name__=='__main__':
    A,R,cert=create()
    w=Work()
    try:learn(A,R,cert,w)
    finally:print(w)
