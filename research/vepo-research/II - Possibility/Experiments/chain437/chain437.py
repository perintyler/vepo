from kernel436 import *
def reorder(ss,a,b,x,d,n,L,h):
    free={1<<ss[n].all.index(ss[n].t.bits[s]):s for s in x[-d:] if len(s)==n}
    y=[s for s in x[::-1][:d] if len(s)!=n]
    states={m:s.m for m,s in ss.items() if m!=n}
    u,v=map(sum,zip(*(ss[m].cost(z) for m,z in states.items()))) if states else (0,0)
    out=[(u,v)]
    for s in y:
        m=len(s)
        t=ss[m]
        p,q=t.cost(states[m])
        states[m]^=1<<t.all.index(t.t.bits[s])
        f,g=t.cost(states[m])
        u+=f-p
        v+=g-q
        out.append((u,v))
    cap=sum(free)
    t=ss[n]
    live={0:0}
    paths=[]
    block=len(a).bit_length()
    for i in range(1,d+1):
        cand={}
        for z,w in live.items():
            extra=i-1-z.bit_count()<len(y)
            L.charge("edges",(cap^z).bit_count()+extra)
            if extra and (z not in cand or cand[z][0]>w):
                cand[z]=w,0
            for bit in bits(cap^z):
                zz=z^bit
                if zz not in cand or cand[zz][0]>w:cand[zz]=w,bit
            if len(cand)>80000:raise OverflowError("frontier")
        live={}
        parent={}
        for z,(w,bit) in cand.items():
            p,q=out[i-z.bit_count()]
            u,v=t.cost(t.m^z)
            value=max(u+p-a[-1-i],v+q-b[-1-i])
            assert min(u+p-a[-1-i],v+q-b[-1-i])>=0
            if value<=h:
                live[z]=w+(1<<(block*value))
                parent[z]=bit
        L.charge("parents",len(live),1000000)
        paths.append(parent)
    z=cap
    result=x[:-d]
    for i in range(d,0,-1):
        bit=paths[i-1][z]
        if bit:result.append(free[bit])
        else:result.append(y[i-z.bit_count()-1])
        z^=bit
    assert z==0
    return result

def main():
    ts,order,L=load()
    W=Work()
    U=balanced([per_length(t,L) for t in ts.values()],W)
    a,b=[h[0][0] for h in U],[h[-1][1] for h in U]
    x=get("cube436")
    assert sorted(x)==sorted(order)
    for j in range(2):
        T=Work()
        ss={n:Score(t,T) for n,t in ts.items()}
        score,h,x=optimize(ss,x,[],a,b,T,809)
        ns=sorted(set(map(len,x[-140:])),key=lambda n:(n!=6,n))
        for n in ns:
            old=x
            x=reorder(ss,a,b,x,140,n,T,h)
            now,g,x=optimize(ss,x,[],a,b,T,h)
            assert now<=score
            if n==6 or now<score:print(j,n,h,g,sum(s!=t for s,t in zip(x,old)),dict(T),flush=True)
            h,score=g,now
        print("pass",j,dict(T))
    V=prefixes(ts,x,L)
    assert sorted(x)==sorted(order)
    assert sum(1<<(10*max(z[0][0]-u,z[-1][1]-v)) for z,u,v in zip(V,a,b))==score
    compare(V,U)
    print("witness",json.dumps([s.decode() for s in x]))
if __name__=="__main__":main()
