from binary440 import *
def residual(groups,a,b):
    X=a-sum(h[0][0] for h in groups.values())
    Y=b-sum(h[-1][1] for h in groups.values())
    return {n:tuple((p-h[0][0],q-h[-1][1]) for p,q in h) for n,h in groups.items() if len(h)>1},X,Y
def necessary(rows,X,Y,L):
    r=0
    for u,v in [(1,10**6),(10**6,1)]+[(i,32-i) for i in range(1,32)]:
        L.charge("terms",sum(map(len,rows.values())))
        gains=sorted([evaluate(h,u,v) for h in rows.values()],reverse=True)
        q=sum(gains)-u*X-v*Y
        for i,c in enumerate(gains):
            if q<=0:break
            r=max(r,i+1)
            q-=c
        assert q<=0
    return r
def trim(group,L):
    best=inf
    out={}
    for p in sorted(group):
        q,mask=group[p]
        if q<best:
            best=q
            out[p]=(q,mask)
    L.charge("labels",len(out))
    return out
def enough(rows,X,Y,L,can=None):
    dp=[{0:(0,0)}]
    for n,h in sorted(rows.items()):
        nxt=[{} for _ in range(len(dp)+1)]
        options=[(0,p,q) for p,q in h]
        if can is None or n in can:options.append((1,0,0))
        for i,choices in enumerate(dp):
            L.charge("moves",len(choices)*len(options))
            for x,(y,mask) in choices.items():
                for j,p,q in options:
                    if x+p<=X and y+q<=Y:
                        v=nxt[i+j]
                        val=(y+q,mask|(j<<n))
                        if x+p not in v or val<v[x+p]:v[x+p]=val
        assert sum(map(len,nxt))<=200000
        dp=[trim(c,L) for c in nxt]
    for i,z in enumerate(dp):
        if z:return i,min(z.values())[1]
    return inf,None

def layers(ts,x):
    d={n:t.old for n,t in ts.items()}
    H={n:t.value(t.old) for n,t in ts.items()}
    yield H.copy()
    for s in x:
        n=len(s)
        d[n]^=ts[n].bits[s]
        H[n]=ts[n].value(d[n])
        yield H.copy()
def budgets(ts,x,L):
    parts=endpoints(ts,L)
    a,b=[product_min([[p[i] for p in row] for row in parts],L) for i in range(2)]
    mid=product_min([[evaluate(f,1,1) for f in per_length(t,L)] for t in ts.values()],L)
    for H,u,v,w in zip(layers(ts,x),a,b,mid,strict=True):
        ceiling=sum(max(p+q for p,q in h) for h in H.values())-w
        yield residual(H,u+758,v+758),ceiling
def main():
    ts,order,L=load()
    x=get("joint438")
    assert sorted(x)==sorted(order)
    A=[]
    W=Work()
    for k,((rows,X,Y),m) in enumerate(budgets(ts,x,L)):
        lo=necessary(rows,X,Y,W)
        hi,mask=enough(rows,X,Y,W)
        assert lo<=hi
        A.append((lo,hi,k,tuple(i.bit_length()-1 for i in bits(mask)),m))
    print("midcap",max(t[-1] for t in A),"counts",sorted(Counter((a,b) for a,b,*_ in A).items()))
    print("largest",sorted(A,reverse=True)[:8])
    print("maxhi",max(A,key=lambda z:z[1]),"arms",sorted(Counter(i for _,_,_,s,_ in A for i in s).items()))
    print("work",dict(L),dict(W))
if __name__=="__main__":main()
