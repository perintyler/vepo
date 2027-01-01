from rfix591 import *
def old_table():
    path=Path(__file__).parent/'fixed.log'
    assert sha256(path.read_bytes()).hexdigest()=='a70f209996a78b7d420b6fd129ec2efb9d4eb72907f08ed0d14807c3ae914551'
    return {int(k):(v,m&~((1<<408)|(1<<409))) for k,(v,m) in json.loads(path.read_text().split('json ')[1]).items()}
def six():
    p,C,J,ix,A,rows=data()
    H=clean()[0][0]+[1591,1601,1602,1603,1604,1605]
    tests=[frozenset(H[j] for j in bits(s)) for s in range(1<<len(H))]
    w=Work()
    T,W,b=price(p)
    query,solve=lower(cores(),W,w)
    z=multi(p,tests,A,rows+[(-2209,)],w)
    z={j:m for j,m in z.items() if m}
    table=old_table()
    @cache
    def validate(m):
        w.charge('check',len(C)+len(p.chunks)*2)
        x=assignment(ix.reference,m)
        live=labels(p.chunks,x)
        return cost(p,x),frozenset(i for i in H if live[i]),all(satisfies(c,x) for c in C) and not x[2209]
    out={}
    bad=Counter()
    for i,D in enumerate(tests):
        m=table[i&255][1]
        P=set()
        w.charge('extract',len(z))
        for t,s in z.items():
            if not s>>i&1:continue
            if pay<=t<TRUE:P.add(t-pay)
            if abs(t)<pay:
                m&=~(1<<abs(t))
                if A[abs(t)]!=(t>0):m|=1<<abs(t)
        v,paid,ways=query(D,P)
        a,h,q=validate(m)
        if not (q and D<=h and a==v+b):
            bad[q,D<=h,round((a-b-v)/p.a.total,8)]+=1
        else:out[i]=(a-ix.loss,m)
    print(len(out),bad.most_common(8),validate.cache_info(),solve.cache_info(),dict(w))
    if not bad:
        c=coverage(out)
        print('charges',len(c),sum(v<0 for v in c.values()),len(set(out.values())))
        for s,v in sorted(c.items()):print([H[i] for i in bits(s)],v/p.a.total)
        print('digest',digest(list(out.values())))
    return H,out
if __name__=='__main__':six()
