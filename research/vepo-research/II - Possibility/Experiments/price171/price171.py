from advice170 import *
def losses(R):
    return [sum(c for i,(c,x,y) in enumerate(R) if q>>i&1) for q in range(1<<len(R))]
def table(n,R,w):
    V=losses(R)
    N=1<<len(V)
    w.charge('size',N,2000000)
    batchbin=[0]*N
    orderbin=[(0,())]*N
    boundbin=[0]*N
    events={}
    for j in bits((1<<n)-1):
        sig=(sum(1<<k for k,(c,a,b) in enumerate(R) if j&a),sum(1<<k for k,(c,a,b) in enumerate(R) if j&b))
        events.setdefault(sig,j)
    for t in sorted(set(V)-{0}):
        def kills(a,b):
            w.charge('loss',len(V))
            return sum(1<<i for i in range(len(V)) if V[miss(i,a,b)]>=t)
        @cache
        def visit(x,y):
            w.charge('states',1,200000)
            bad=kills(x&~y,y&~x)
            batchbin[bad]=max(batchbin[bad],t)
            maximal={}
            for (a,b),name in events.items():
                if not a&~x and not b&~y:continue
                for extra,suffix in visit(x|a,y|b).items():
                    w.charge('edges',1)
                    key=bad|extra
                    w.charge('tests',len(maximal))
                    if any(not key&~k for k in maximal):continue
                    maximal={k:q for k,q in maximal.items() if k&~key}
                    maximal[key]=(name,)+suffix
            if not maximal:maximal[bad]=()
            w.charge('labels',len(maximal),1000000)
            return maximal
        for idx,q in visit(0,0).items():orderbin[idx]=(t,q)
        visit.cache_clear()
        for a,b in orders(n,R,Work()):
            idx=kills(a,b)
            boundbin[idx]=max(boundbin[idx],t)
    for arr in (batchbin,orderbin,boundbin):
        for b in bits(N-1):
            w.charge('propagate',N//2)
            for i in range(N):
                if not i&b:arr[i]=max(arr[i],arr[i|b])
    for i in range(1,N):assert batchbin[i]<=orderbin[i][0]<=boundbin[i]
    return batchbin,orderbin,boundbin
def actual(n,R,seq):
    assert len(seq)==len(set(seq))
    order=seq+tuple(bits(((1<<n)-1)^sum(seq)))
    time={i:k for k,i in enumerate(order)}
    assert len(time)==n
    z=[]
    intervals=[(c,min(time[i] for i in bits(a)),min(time[i] for i in bits(b))) for c,a,b in R]
    for q in range(1<<len(R)):
        steps=Counter()
        for i,(c,a,b) in enumerate(intervals):
            first=b if q>>i&1 else a
            steps[first]+=c
            steps[max(a,b)]-=c
        now=peak=0
        for k,v in sorted(steps.items()):
            now+=v
            peak=max(now,peak)
        z.append(peak)
    return z
def run():
    for tag,n,paths,rows in graphs():
        w=Work()
        R=equiv(rows)
        B,F,H=table(n,R,w)
        out=[]
        for k in range(1,(1<<len(R))+1):
            menus=[i for i in range(1,len(F)) if i.bit_count()==k]
            v,i=min((F[i][0],i) for i in menus)
            values=actual(n,R,F[i][1])
            assert v==min(values[b.bit_length()-1] for b in bits(i))
            out.append((k,min(B[j] for j in menus),v,min(H[j] for j in menus),i))
        print(tag,out,dict(w),flush=True)
if __name__=='__main__':run()
