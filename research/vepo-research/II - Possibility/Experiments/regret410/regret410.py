from scope407 import *
from watch_family import NAMES, factors
from watch_tree import Budget

def measures(names,p):
    visited=Counter()
    budget=Budget()
    losses=[defaultdict(dict) for _ in range(4)]
    for k,local,on,e,scope,g in factors(names,p,budget):
        total=next(c for x,c,z in g if not x)
        fixed=[learn(e,total,m,visited) for m in ("front","back",1)]
        for x,c,z in g:
            greedy=learn(e,c,1,visited)
            for j,T in enumerate(fixed+[greedy]):
                visited["testing"]+=len(c)
                val=sum(w*walk(T,s)[0] for s,w in c.items())
                assert val>=z
                losses[j][k][scope,x|on]=val-z
    assert visited["testing"]<40000000
    print(dict(visited))
    for loss in losses:
        out=[]
        for t in loss.values():
            scope=next(iter(t))[0]
            scores={x:t.get((scope,x),0) for x in rows(scope)}
            for bit in bits(scope):
                if all(scores[x]==scores[x^bit] for x in scores):
                    scores={x:v for x,v in scores.items() if not x&bit}
                    scope^=bit
            if scope:
                out.append((scope,scores))
            else:
                assert scores=={0:0}
        yield out

def summary(n,tables):
    # zero count, maximum, multiplicity and witness
    h=[(s,{x:(int(v==0),v,1,0) for x,v in t.items()}) for s,t in tables]
    maxw=work=0
    def collect(a,x):
        z,b,m,q=1,0,1,0
        for s,t in a:
            f,v,c,w=t[s&x]
            z*=f
            b+=v
            m*=c
            q|=w
        return z,b,m,q
    for _ in range(n):
        scopes=defaultdict(int)
        for s,t in h:
            for u in bits(s):
                scopes[u]|=s
        if not scopes:break
        u=min(scopes,key=lambda i:(scopes[i].bit_count(),i))
        a=[(s,t) for s,t in h if s&u]
        h=[(s,t) for s,t in h if not s&u]
        k=scopes[u]^u
        maxw=max(maxw,k.bit_count()+1)
        work+=len(a)<<k.bit_count()+1
        if work>40000000 or k.bit_count()>19:raise OverflowError
        out={}
        for x in rows(k):
            z,b,m,q=collect(a,x)
            f,v,c,w=collect(a,x|u)
            out[x]=z+f,max(b,v),(m if b>=v else 0)+(c if b<=v else 0),q if b>=v else (w|u)
        h.append((k,out))
    used=0
    for s,t in tables:used|=s
    z,b,m,q=collect(h,0)
    assert sum(t[s&q] for s,t in tables)==b
    free=n-used.bit_count()
    total=sum(sum(t.values())<<(n-s.bit_count()) for s,t in tables)
    print("bounds",len(tables),used.bit_count(),maxw,work)
    return z<<free,b,m<<free,q,total

def study(p):
    for method,t in zip(["front","back","blind","greedy"],measures(NAMES,{s.encode():w for s,w in p.items()})):
        z,b,m,q,G=summary(85,t)
        print(method,"zero",z,z/2**85,"max",b,m,hex(q),"mean",G,G/2**85)
        d={}
        for k,a,h,s in scopes(NAMES,{}):
            chosen=tuple(x for x,y in a.items() if y&q)
            if chosen:d[k]=chosen
        c,stats=samples(d,p)
        v=cost(train(d,c,0)[0],d,c)
        if method=="blind":
            raw=defaultdict(Counter)
            for k,a,h,s in scopes(NAMES,p):
                for (word,_),weight in h.items():
                    raw[k][word]+=weight
            tree=train(d,raw,1)[0]
        else:
            tree=train(d,c,1 if method=="greedy" else method)[0]
        assert cost(tree,d,c)==v+b
        print("witness",v,v+b)

if __name__=="__main__":
    for label,p in profiles(sys.argv[1],NAMES):
        if label.endswith("quotes"):
            print(label)
            study(p)
