from curve413 import *
BIG=10**8
def conv(a,b,L):
    L.add("convolution",len(a)*len(b))
    z=[BIG]*(len(a)+len(b)-1)
    for i,v in enumerate(a):
        if v>=BIG:continue
        for j,u in enumerate(b):
            if u+v<z[i+j]:
                z[i+j]=u+v
    return z

def outside(p,L):
    left=[[0]]
    for a in p:
        left.append(conv(left[-1],a,L))
    right=[0]
    out=[]
    for i in reversed(range(len(p))):
        out.append(conv(left[i],right,L))
        right=conv(right,p[i],L)
    return left[-1],out[::-1]

def option(t,old,req,L):
    mask,flags=req
    init=old&t.opt
    n=t.opt.bit_count()
    best=[BIG]*(n+1)
    for terms in t.costs:
        v=[t.mass(t.queries)]
        rest=t.opt
        for m,tab in terms:
            rest^=m
            if not m:
                v=[x+tab[0] for x in v]
                continue
            p=[BIG]*(m.bit_count()+1)
            L.add("visits",len(tab))
            for x,score in tab.items():
                y=(x^init)&m
                if (y^flags)&mask&m:continue
                j=y.bit_count()
                if score<p[j]:p[j]=score
            v=conv(v,p,L)
        if rest:
            lo=(rest&flags).bit_count()
            hi=lo+(rest&~mask).bit_count()
            v=conv(v,[0 if lo<=i<=hi else BIG for i in range(rest.bit_count()+1)],L)
        best=list(map(min,best,v))
    if not t.fixed and not (init^flags)&mask:
        best[init.bit_count()]=0
    return best

def make(a,b,c):
    L=Lim()
    ts=[]
    curves=[]
    for k in sorted(a.keys()|b.keys()):
        t=Table(k,a[k],b[k],c[k],L)
        old=sum(t.index[s] for s in a[k])
        ts.append((t,old))
        curves.append(option(t,old,(0,0),L))
    print("tables",dict(L))
    return ts,curves

def margins(ts,curves):
    L=Lim()
    best,out=outside(curves,L)
    m={}
    for i,(t,old) in enumerate(ts):
        for bit in onebits(t.opt):
            v=[]
            for flag in (0,bit):
                c=option(t,old,(bit,flag),L)
                full=conv(c,out[i],L)
                v.append([x-y for x,y in zip(full,best,strict=True)])
            assert all(min(x,y)==0 for x,y in zip(*v))
            m[i,bit]=v
    print("margins",dict(L))
    return best,m,out

def windows(m,h):
    return {key:(1+max(j for j,v in enumerate(b) if v>h),min(j for j,v in enumerate(a) if v>h)) for key,(a,b) in m.items()}
def edf(w):
    left=set(w)
    order=[]
    for j in range(1,len(left)+1):
        cand=[v for v in left if w[v][0]<=j]
        if not cand:return None
        q=min(cand,key=lambda v:(w[v][1],v))
        if w[q][1]<j:return None
        left.remove(q)
        order.append(q)
    return order
def threshold(m,cap=True):
    lo,hi=-1,1
    def ok(h):
        w=windows(m,h)
        return edf(w) is not None if cap else all(x<=y for x,y in w.values())
    while not ok(hi):
        hi*=2
    while hi>lo+1:
        mid=(hi+lo)//2
        if ok(mid):hi=mid
        else:lo=mid
    return hi
