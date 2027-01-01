from ext458 import *

def packer(R,keep,order,L):
    pool={0}
    for i in keep:
        for m,tab in R[i]:pool.update(tab)
    rank={b:k for k,b in enumerate(order)}
    ids={m:k for k,m in enumerate(sorted(pool,key=lambda m:(-min((rank[b] for b in bits(m)),default=len(rank)),m)))}
    assert ids[0]==0
    allq={}
    bound=0
    for i in keep:
        Q=[]
        for m,tab in R[i]:
            q=tuple(polynomial([(m,{x:v[k] for x,v in tab.items()})],L) for k in range(3))
            Q.append((m,q))
        bound=max(bound,sum(sum(abs(v) for v in q.values()) for m,r in Q for q in r))
        allq[i]=Q
    width=(4*bound).bit_length() or 1
    def encode(poly):
        L.charge("packing",sum(map(len,poly)))
        return tuple(sum(c<<(width*ids[x]) for x,c in q.items()) for q in poly)
    start={}
    steps={}
    total=0
    for i in keep:
        initial=(0,0,0)
        delta={b:(0,{0:((0,0,0),)*2}) for b in order}
        for m,polys in allq[i]:
            cols=[b for b in order if b&m]
            prefix=0
            for b in cols:
                delta[b]=(prefix,{})
                prefix|=b
            def make(k,x,Q):
                nonlocal total
                L.charge("encoding_nodes",1,2000000)
                value=encode(Q)
                if k==len(cols):return value
                b=cols[k]
                lo=tuple({s:v for s,v in q.items() if not s&b} for q in Q)
                hi=tuple(q.copy() for q in lo)
                for a,q in zip(hi,Q,strict=True):
                    for s,v in q.items():
                        if s&b:a[s^b]=a.get(s^b,0)+v
                change=sub(make(k+1,x,lo),value),sub(make(k+1,x|b,hi),value)
                delta[b][1][x]=change
                total+=sum(1+v.bit_length()//8 for opt in change for v in opt)
                if total>96<<20:raise OverflowError("payload")
                return value
            initial=add(initial,make(0,0,polys))
        steps[i]=delta
        start[i]=initial
    L.charge("encoding_bytes",total,96<<20)
    return start,steps,total,width,len(ids)
def key(k,a,b,V):
    p=V[a[0]][0]
    o=V[b[0]][1]
    return (k,len(a),*(V[i][0]-p for i in a[1:]),*(V[i][2]-o for i in a),*(V[j][1]-o for j in b[1:]))
