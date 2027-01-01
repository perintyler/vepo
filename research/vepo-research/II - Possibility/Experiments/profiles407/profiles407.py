from scope407 import *
from random import Random

def tables407(names,p):
    a=list(scopes(names,p))
    n=sum(1<<s.bit_count() for _,_,_,s in a)
    print("rows",n,"width",max(s.bit_count() for _,_,_,s in a))
    if n>200000:
        raise OverflowError
    work=Counter()
    tables={}
    gap=Counter()
    for k,d,h,s in a:
        t={}
        for x in rows(s):
            work['occ']+=len(h)
            e,c=profile(d,h,x)
            if not e or not c:
                t[x]=0
                continue
            work["active"]+=1
            tree=learn(e,c,0,work)
            z=sum(w*walk(tree,u)[0] for u,w in c.items())
            t[x]=z
            R={u:w for u,w in c.items() if u not in e}
            work["bound"]+=k[1]*(len(R)+len(e))
            lo=min(sum(w for u,w in R.items() if u[i] in {v[i] for v in e}) for i in range(k[1]))
            lb=k[1]*sum(c[v] for v in e)+sum(R.values())+lo
            assert lb<=z
            if z>lb:
                gap[k,z-lb]+=1
            assert work["occ"]+work["bound"]+work["rows"]<=40000000
        tables[k]=(s,t)
    print("work",dict(work),"gap",sorted(gap.items())[:15],sum(gap.values()))
    return tables

def score407(tables,x):
    return sum(t[x&s] for s,t in tables.values())

def naive(names,p,x):
    d={}
    for k,m,h,s in scopes(names,{}):
        e=tuple(w for w,v in m.items() if x&v)
        if e:
            d[k]=e
    b,stats=samples(d,p)
    t,work=train(d,b,0)
    return cost(t,d,b)
def review(names,p,t):
    a=list(scopes(names,p))
    for x in (0,MASK,ALL):
        z=score407(t,x)
        assert z==naive(names,p,x)
        independent=sum(t[k][1][x&sum(d.values())] for k,d,h,s in a)
        print("policy",hex(x),z,independent)
    print("mass",sum(sum(v.values())<<(85-s.bit_count()) for s,v in t.values()))
if __name__=="__main__":
    names,pre=assemble(sys.argv[1])
    for label,p in profiles(sys.argv[1],names):
        if label.endswith("quotes"):
            print(label)
            t=tables407(names,p)
            review(names,p,t)
    tnames=["a","b"]
    p=Counter(["a/b","b/a","a/a/b","a/b/a","b/b","/ab/","a//b","x/b"])
    t=tables407(tnames,p)
    for x in range(512):
        assert score407(t,x)==naive(tnames,p,x)
    print("tiny passed",len(t))
    try:
        tables407(names,Counter(["/".join(names+["log"])]))
        assert False
    except OverflowError:
        print("wide guard")
