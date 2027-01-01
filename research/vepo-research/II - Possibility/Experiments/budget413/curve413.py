from compile412 import *
from math import inf

def merge(a,b):
    if a is None or a[0]>b[0]:return b
    if a[0]<b[0]:return a
    return a[0],min(a[1],b[1]),a[2]&b[2],a[3]|b[3]

def combine(a,b,L):
    v=[None]*(len(a)+len(b)-1)
    L.add("pairs",len(a)*len(b))
    for i,(x,q,g,h) in enumerate(a):
        for j,(y,r,l,m) in enumerate(b):
            v[i+j]=merge(v[i+j],(x+y,q|r,g|l,h|m))
    return v
def point(v,s):
    return v,s,s,s

def roots(t,old,L):
    # local transition masks in index space
    m=t.opt.bit_count()
    base=t.mass(t.queries)
    init=old&t.opt
    A=init.bit_count()
    for terms in t.costs:
        u=[point(base,0)]
        rest=t.opt
        for group,costs in terms:
            assert group&rest==group
            rest^=group
            v=[None]*(group.bit_count()+1)
            for x,z in costs.items():
                y=(x^init)&group
                j=y.bit_count()
                v[j]=merge(v[j],point(z,y))
            u=combine(u,v,L)
        if rest:
            v=[]
            q=0
            for _ in range(rest.bit_count()+1):
                v.append((0,q,rest if q==rest else 0,rest if q else 0))
                if q!=rest:q|=(rest^q)&-(rest^q)
            u=combine(u,v,L)
        assert len(u)==m+1
        if not t.fixed:
            u[A]=merge(u[A],point(0,init))
        yield u

def best(curves):
    w=None
    for v in curves:
        if w is None:w=v
        else:w=[merge(x,y) for x,y in zip(w,v,strict=True)]
    return w

def greedy(t,old,L,rev):
    y=t.opt if rev else 0
    def score(s):
        L.add("greedy_terms",sum(map(len,t.costs)))
        return t.choose(old^s)[0]
    ans=[point(score(y),y)]
    while avail:=(y if rev else y^t.opt):
        z,y=min((score(y^x),y^x) for x in onebits(avail))
        ans.append(point(z,y))
    return ans[::-1] if rev else ans

def onebits(n):
    while n:
        yield n&-n
        n&=n-1

def local(t,old,L):
    first={t.choose(d)[1] for d in (old,old^t.opt)}-{None}
    curves=list(roots(t,old,L))
    if not first:first={0}
    exact=best(curves)
    fixed=best([curves[i] for i in sorted(first)])
    a,b=[greedy(t,old,L,r) for r in (False,True)]
    return [exact,fixed,a,b,best([a,b])]

def joint(a,b,c):
    L=Lim()
    curves=[[point(0,0)] for _ in range(6)]
    replays=[]
    offset=0
    for k in sorted(a.keys()|b.keys()):
        t=Table(k,a[k],b[k],c[k],L)
        old=sum(t.index[x] for x in a[k])
        d=local(t,old,L)
        d.append(best([d[1],d[-1]]))
        for j,v in enumerate(d):
            if not j:
                for i,(score,x,g,h) in enumerate(v):
                    assert g&x==g and x&h==x and x.bit_count()==i
                    assert t.replay(old^x,c[k])==score
                    L.add("local_replay",len(c[k]))
            shifted=[(z,x<<offset,g<<offset,h<<offset) for z,x,g,h in v]
            curves[j]=combine(curves[j],shifted,L)
        replays.append((k,t,old,offset))
        offset+=len(t.keys)
    for j,(v,x,g,h) in enumerate(curves[0]):
        assert x.bit_count()==j and g&x==g and h&x==x
        val=0
        for k,t,old,offset in replays:
            y=(x>>offset)&t.opt
            val+=t.choose(old^y)[0]
            L.add("global_replay",sum(map(len,t.costs)))
        assert val==v
    return curves,L,replays

def explain(q,ts):
    return [s.decode() for k,t,old,offset in ts for s,v in t.index.items() if (v<<offset)&q]

def report(curves,L,ts):
    opt=curves[0]
    print("charges",dict(L))
    print("size",len(opt),"unique",sum(g==h for v,x,g,h in opt))
    for name,v in zip(["fixed","forward","reverse","bi","mixed"],curves[1:]):
        gap=[a[0]-b[0] for a,b in zip(v,opt)]
        assert min(gap)>=0
        i=gap.index(max(gap))
        print(name,sum(z>0 for z in gap),sum(gap),max(gap),i,opt[i][0],v[i][0])
    losses=[(j,x[2]&~y[3]) for j,(x,y) in enumerate(zip(opt,opt[1:])) if x[2]&~y[3]]
    print("forced",len(losses),[(j,len(explain(q,ts))) for j,q in losses[:12]])
    if losses:
        j,q=losses[0]
        print("witness",j,explain(q,ts),opt[j][0],opt[j+1][0])
    print("canonical chain reversals",sum(bool(x[1]&~y[1]) for x,y in zip(opt,opt[1:])))
    print("range",opt[0][0],opt[-1][0],min(z for z,*_ in opt),max(z for z,*_ in opt))

if __name__=="__main__":
    (a,_),(b,c)=acquire(sys.argv[1])
    report(*joint(a,b,c))
