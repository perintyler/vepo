from tangent433 import *
def restricted(roots,x,b):
    for c,q in roots:
        if not x:
            yield c,q
            continue
        p=Counter()
        for m,z in q.items():
            if m&x and not b:continue
            p[m&~x]+=z
        yield c+p.pop(0,0),{m:z for m,z in p.items() if z}

def paired(t,u,v,L,x=0,first=0,last=0,D=1,tags=None):
    A,B=compress(t,L)
    mask=t.opt^x
    assert x==0 or x.bit_count()==1 and x&t.opt
    _,m=metrics(t)
    p={i:v*b-u*a for i,(a,b) in m.items() if mask&i}
    def side(options,w,sign):
        for c,q in options:
            g=join(q,p,4*w,sign,L)
            yield [z+4*w*c for z in minpoly(mask,g,L)],c,q
    S,T=[sorted(side(restricted(roots,x,flag),w,sign),key=lambda r:sum(r[0])) for roots,flag,w,sign in [(A,first,u,1),(B,last,v,-1)]]
    out=[inf]*(1+mask.bit_count())
    tags=tags or {}
    if not t.fixed:
        y=t.old&mask
        a=t.value(t.old^y^(first*x))[0][0]
        b=t.value(t.old^y^(last*x))[-1][1]
        out[y.bit_count()]=(u*a+v*b)*D+sum(tags.get(i,0) for i in bits(y))
    for f,c,a in S:
        for g,d,b in T:
            L.charge("roots",1)
            if all((i+j)*D>=4*z for i,j,z in zip(f,g,out,strict=True)):continue
            L.charge("live",1)
            q=join(a,b,u*D,v*D,L)
            for i,z in tags.items():q[i]=q.get(i,0)+z
            h=minpoly(mask,q,L)
            out=[min(i,j+(u*c+v*d)*D) for i,j in zip(out,h,strict=True)]
    return out
def costs(ts,L):
    rows=endpoints(ts,L)
    return [product_min([[p[i] for p in row] for row in rows],L) for i in range(2)]
def witness(ts,a,b,k,L):
    M=1+sum(t.n*max(t.mass[0]) for t in ts.values())
    words=sorted(s for t in ts.values() for s,x in t.bits.items() if x&t.opt)
    D=1<<len(words)
    tag={s:1<<i for i,s in enumerate(words)}
    answers=[]
    for j in [0,1]:
        u,v=235*M+(j==0),111*M+(j==1)
        row=product_min([paired(t,u,v,L,D=D,tags={x:tag[s] for s,x in t.bits.items() if x&t.opt}) for t in ts.values()],L)
        val,y=divmod(row[k],D)
        assert y.bit_count()==k
        sel={s for s in words if tag[s]&y}
        answers.append(sel)
        hs=[t.value(t.old^t.mask(s for s in sel if len(s)==n)) for n,t in ts.items()]
        A,B=sum(h[0][0] for h in hs),sum(h[-1][1] for h in hs)
        assert A*u+B*v==val
        print("witness",j,k,A-a[k],B-b[k],235*(A-a[k])+111*(B-b[k]))
    return answers
def dispute(ts,a,b,L):
    s,t=witness(ts,a,b,596,L)
    for w in sorted(s^t):
        q=ts[len(w)]
        m=q.bits[w]
        print(w,int(w in t),q.weight(m),metrics(q)[1][m])
    print("work",dict(L))
    return sorted(s^t)
if __name__=="__main__":
    ts,order,L=load()
    dispute(ts,*costs(ts,L),Work())
