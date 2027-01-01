from prior216 import *

def candidates(g,R,w):
    P=union(y for a,b,c,y,m in R if c and a&~b)
    N=union(y for a,b,c,y,m in R if c and b&~a)
    J={b:(b|g.pred[b])&N for b in bits(P)}
    d={0}
    for v in sorted(set(J.values())):
        w.charge("union",len(d))
        d|={s|v for s in d}
        if len(d)>20000:raise OverflowError("candidates")
    w.charge("decode",len(d)*len(J))
    result=[union(b|g.pred[b]for b in J if not J[b]&~s)for s in sorted(d)]
    assert len(set(result))==len(result) and all(x&N==s for x,s in zip(result,sorted(d)))
    return result

def varying(R,bases):
    return [(a,b,c,y)for a,b,c,y,m in R if c and a!=b and any(x&y for x in bases) and not all(x&y for x in bases)]

def system(R,bases,n,w):
    T=varying(R,bases)
    labels=sorted({p for r in T for p in r[:2] if p})
    tags={p:1<<j for j,p in enumerate(labels)}
    vectors=[[tags.get(b if x&y else a,0)for x in bases] for a,b,c,y in T]
    sig={}
    w.charge('features',n*len(labels))
    for i in range(n):
        s=sum(bit for p,bit in tags.items()if p>>i&1)
        if s:sig.setdefault(s,1<<i)
    def winners(s):
        w.charge("score",len(T)*len(bases))
        scores=[0]*len(bases)
        for row,(_,_,c,y)in zip(vectors,T):
            for i,mask in enumerate(row):
                if mask&s:scores[i]+=c
        m=min(scores)
        return sum(1<<i for i,v in enumerate(scores)if v==m)
    return sig,winners,len(labels)

def hit(requirements,l,w):
    if l>18:raise OverflowError('hit')
    for k in range(1,l+1):
        for c in combinations(range(l),k):
            z=sum(1<<i for i in c)
            w.charge("hitting",len(requirements))
            if all(z&m for m in requirements):return z

def analyze(g,R,n,w):
    bases=candidates(g,R,w)
    sig,winners,width=system(R,bases,n,w)
    samples={0:0}
    def extend(front,s,x):
        w.charge("joins",len(front))
        for a,b in list(front.items()):
            samples.setdefault(a|s,b|x)
            if len(samples)>200000:raise OverflowError("states")
    if width<=17:
        for s,x in sig.items():extend(samples,s,x)
    else:
        samples.update(sig)
        for s,x in sig.items():extend(sig,s,x)
        samples[union(sig)]=(1<<n)-1
    req={}
    for s,x in samples.items():
        key=winners(s)
        if key not in req:req[key]=x
    w['count']=len(samples)
    z=hit(req,len(bases),w)
    return bases,req,z,width<=17
def value(R,x,m):
    return sum(c for a,b,c,y,_ in R if (b if x&y else a)&m)
if __name__=='__main__':
    for t,n,g,R,(v,u,ind,old,new)in fixtures():
        w=Work()
        bases,req,z,exact=analyze(g,R,n,w)
        assert sum(min(value(R,x,1<<i)for x in bases)for i in range(n))==v[1]+ind[1]
        assert min(value(R,x,(1<<n)-1)for x in bases)==v[-1]+ind[-1]
        for key,m in req.items():
            vals=[value(R,x,m)for x in bases]
            assert sum(1<<i for i,a in enumerate(vals)if a==min(vals))==key
        print(t,bases,sorted(req),z,z.bit_count(),exact,w,flush=True)
        print('graph',t,json.dumps(req),flush=True)
