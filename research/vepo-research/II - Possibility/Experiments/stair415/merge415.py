from grid415 import *
def pathcost(t,old,order):
    v=[t.choose(old)[0]]
    for x in order:
        old^=x
        v.append(t.choose(old)[0])
    return v

def leaf(t,old,curve,L):
    candidates=[]
    for rev in (False,True):
        masks0=[x[1] for x in greedy(t,old,L,rev)]
        seq=[x^y for x,y in zip(masks0,masks0[1:])]
        candidates.append(seq)
    if t.opt.bit_count()<=10:
        L.add("subset",sum(map(len,t.costs))<<t.opt.bit_count())
        d={0:(0,0,0)}
        for s in masks(t.opt):
            if s:
                e=t.choose(s^old)[0]-curve[s.bit_count()]
                d[s]=min((max(e,d[s^x][0]),e+d[s^x][1],x) for x in onebits(s))
        order=[]
        s=t.opt
        while s:
            x=d[s][-1]
            order.append(x)
            s^=x
        candidates.append(order[::-1])
    def rank(seq):
        gaps=[v-z for v,z in zip(pathcost(t,old,seq),curve)]
        return max(gaps),sum(gaps)
    return min(candidates,key=rank)
def combine_orders(A,B,L):
    x,c,a=A
    y,d,b=B
    target=conv(c,d,L)
    h,total,path=grid(a,b,target,L)
    seq=[x[i-1] if i>u else y[j-1] for (u,v),(i,j) in zip(path,path[1:])]
    return seq,target,[a[i]+b[j] for i,j in path]
def pack(items,L):
    while len(items)>1:
        items=[combine_orders(a,b,L) for a,b in zip(items[::2],items[1::2])]+(items[-1:] if len(items)%2 else [])
    return items[0]
def check(ts,best,ans):
    seq,c,p=ans
    assert best==c and len(set(seq))==len(seq)==len(best)-1
    active=[0]*len(ts)
    val=best[0]
    for j,(i,x) in enumerate(seq,1):
        t,old=ts[i]
        assert x&t.opt==x and x.bit_count()==1
        val+=t.choose(old^active[i]^x)[0]-t.choose(old^active[i])[0]
        active[i]^=x
        assert p[j]==val
    excess=[v-w for v,w in zip(p,c)]
    assert min(excess)==0
    return max(excess),excess.index(max(excess)),sum(excess)

def leaves(ts,curves,L):
    items=[]
    for i,((t,old),c) in enumerate(zip(ts,curves)):
        q=leaf(t,old,c,L)
        items.append(([(i,x) for x in q],c,pathcost(t,old,q)))
    return items

def small(t,old,rest,best,L):
    n=t.opt.bit_count()
    L.add("edges",(len(rest)*(n+2))<<(n-1))
    d={}
    for x in masks(t.opt):
        cost=t.choose(old^x)[0]
        k=x.bit_count()
        row=[BIG]*len(rest)
        for j,w in enumerate(rest):
            pre=min((d[x^bit][j] for bit in onebits(x)),default=BIG if j else 0)
            if j:pre=min(pre,row[j-1])
            row[j]=max(pre,cost+w-best[j+k])
        d[x]=row
    return d[t.opt][-1]
if __name__=="__main__":
    (a,_),(b,c)=acquire(sys.argv[1])
    ts,curves=make(a,b,c)
    best,out=outside(curves,Lim())
    L=Lim()
    items=leaves(ts,curves,L)
    print("leaf",sorted([(max(v-x for v,x in zip(p,d)),t.k,t.opt.bit_count()) for (_,d,p),(t,_) in zip(items,ts)],reverse=True)[:10])
    print("small",sorted([(small(t,old,o,best,L),t.k) for (t,old),o in zip(ts,out) if 1<=t.opt.bit_count()<=8],reverse=True)[:6])
    r=Random(415)
    for j in range(5):
        if j:r.shuffle(items)
        ans=pack(items,L)
        print("achieved",check(ts,best,ans))
    print("work",dict(L))
