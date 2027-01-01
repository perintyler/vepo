from poly432 import *
def minpoly(m,q,L):
    free,components0=components(m,q)
    row=list(accumulate(sorted(q.get(b,0) for b in bits(free)),initial=0))
    for c in components0:
        L.charge("filter",len(q))
        p={k:v for k,v in q.items() if k&c}
        n=c.bit_count()
        if n<=10:
            L.charge("rows",1<<n)
            z=transform({x:p.get(x,0) for x in subsets(c)},c,L,1)
            r=[inf]*(1+n)
            for x,u in z.items():r[x.bit_count()]=min(r[x.bit_count()],u)
        else:
            L.charge("branches",1,200000)
            def key(b):
                L.charge("cut",len(p))
                _,cs=components(c^b,{x:v for x,v in p.items() if not x&b})
                return max((x.bit_count() for x in cs),default=0),-sum(bool(x&b) for x in p),b
            b=min(bits(c),key=key)
            lo={x:v for x,v in p.items() if not x&b}
            hi=lo.copy()
            for x,v in p.items():
                if x&b:hi[x^b]=hi.get(x^b,0)+v
            delta=hi.pop(0,0)
            z=minpoly(c^b,lo,L)
            w=minpoly(c^b,{x:v for x,v in hi.items() if v},L)
            r=[min(x,y) for x,y in zip(z+[inf],[inf]+[v+delta for v in w],strict=True)]
        row=convolve(row,r,L)
    return row

def local(t,u,v,L):
    A,B=compress(t,L)
    _,m=metrics(t)
    p={x:v*b-u*a for x,(a,b) in m.items()}
    def side(options,w,sign):
        for c,q in options:
            g=join(q,p,4*w,sign,L)
            yield [x+4*w*c for x in minpoly(t.opt,g,L)],c,q
    S,T=list(side(A,u,1)),list(side(B,v,-1))
    out=[inf]*(1+t.opt.bit_count())
    if not t.fixed:out[t.old.bit_count()]=0
    for f,x,a in sorted(S,key=lambda r:sum(r[0])):
        for g,y,b in sorted(T,key=lambda r:sum(r[0])):
            L.charge("roots",1)
            if all(i+j>=4*z for i,j,z in zip(f,g,out,strict=True)):continue
            L.charge("live",1)
            q=join(a,b,u,v,L)
            h=minpoly(t.opt,q,L)
            out=[min(i,j+u*x+v*y) for i,j in zip(out,h,strict=True)]
    return out
def main():
    ts,order,L=load()
    size(ts,L)
    rows=endpoints(ts,L)
    a,b=[product_min([[p[i] for p in row] for row in rows],L) for i in range(2)]
    W=Work()
    try:
        vals=product_min([local(t,10,6,W) for t in ts.values()],W)
        peak=max((Fraction(z-10*x-6*y,16),k) for k,(z,x,y) in enumerate(zip(vals,a,b,strict=True)))
        print("bound",peak)
    finally:print("charges",dict(L),dict(W))
if __name__=="__main__":main()
