from sum481 import *
from sample482 import local,saved
from spelling_roots import polynomial
from spelling_cover import difference,hit

def partial(M,B,req,L):
    P=[polynomial(row,L) for row in M.roots]
    out=set()
    def rec(f,x,bounds,T):
        L.charge("nodes",1,200000)
        vote=Counter()
        nextT={}
        lo,hi=list(bounds[0]),list(bounds[1])
        for j,p in T.items():
            L.charge("ranges",len(p))
            c=p.get(0,0)
            left=c+sum(v for m,v in p.items() if m and v<0)
            right=c+sum(v for m,v in p.items() if m and v>0)
            if right<0:return
            for b in range(B+1):
                if right<=b:lo[b]|=1<<j
                if left>b:hi[b]&=~(1<<j)
            if any((lo[b]^hi[b])>>j&1 for b in range(B+1)):
                nextT[j]=p
                for m,v in p.items():
                    L.charge('votes',m.bit_count())
                    for k in bits(m):vote[k]+=abs(v)
        def hit_req(z):
            L.charge("req",len(req))
            return any(z&q==q for q in req)
        if hit_req(lo[0]):return
        if not vote:
            assert lo==hi
            for b,z in enumerate(lo):
                if not hit_req(z):out.add((b,f,x,z))
            return
        k=max(vote,key=vote.get)
        for a in (0,k):
            residual={}
            for j,p in nextT.items():
                d={m:v for m,v in p.items() if not m&k}
                if a:
                    for m,v in p.items():
                        if m&k:d[m^k]=d.get(m^k,0)+v
                residual[j]={m:v for m,v in d.items() if v}
            rec(f|k,x|a,(lo,hi),residual)
    for i in retain(M,L):
        rec(0,0,([0]*(B+1),[(1<<M.n)-1]*(B+1)),{j:difference(p,P[i]) for j,p in enumerate(P)})
    return out

def small(M,B,req,L):
    s,W,R=collect(M,B,L)
    out=set()
    for b in range(B+1):
        a=set()
        for x,r in R.items():
            z=r[b]
            L.charge('req',len(req))
            if not any(q&z==q for q in req):a.add((s,x,z))
        for k in bits(s):
            L.charge('fold',len(a))
            a={(m^k,x&~k,z) if (m,x^k,z) in a else (m,x,z) for m,x,z in a}
        out.update((b,*v) for v in a)
    return out

def minimize(C):
    req=[]
    for z in sorted(C,key=lambda m:(m.bit_count(),m)):
        if not any(q&z==q for q in req):req.append(z)
    return req

def events(M,B,C,L,oracle=False):
    req=minimize(C)
    raw=(partial if oracle or M.optional.bit_count()>10 else small)(M,B,req,L)
    req=minimize(set(req)|{z for b,m,x,z in raw if b==B})
    loss=sorted((b,m,x,z) for b,m,x,z in raw if b<B and not any(z&q==q for q in req))
    L.charge("cubes",len(loss),100000)
    return req,loss

def run(cache,B,W,A,L,detail=False):
    names,data0,fixed,C,ts=lazydata(cache,W)
    F={}
    curves={}
    for n,t in ts.items():
        M=make(t,C,W)
        r=curves[n]=local(M,A,B)
        if r[0][0]>r[B][0]:
            req,loss=events(M,B,saved[n],L)
            F[n]=M.prices,req,loss
            if detail:print('length',n,len(req),len(loss),[sum(b==j for b,*q in loss) for j in range(B)],len({(b,z) for b,m,x,z in loss}),L['nodes'],flush=True)
    return F,curves

if __name__=='__main__':
    W,A,L=Work(),Work(),Work()
    try:
        F,curves=run(sys.argv[1],2,W,A,L,True)
        print('result',len(F),sum(len(r) for w,r,e in F.values()),sum(len(e) for w,r,e in F.values()))
    finally:print(dict(W),dict(A),dict(L))
