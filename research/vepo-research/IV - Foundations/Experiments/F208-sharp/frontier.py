from functools import cache
from itertools import groupby
from bisect import bisect_left
ops=0
def step():
    global ops
    if ops==525000:raise StopIteration()
    ops+=1
def after(m,M):
    groups=[(x,y,len(list(g))) for (x,y),g in groupby(zip(m,M))]
    ends=sorted(set(m+M+(0,len(m))))
    sizes=[b-a for a,b in zip(ends,ends[1:])]
    replies=set()
    def rec(g,h,u,v):
        step()
        if g==len(groups):
            r=tuple(sum(y for b,y in zip(ends[1:],v) if b<=t) for t in u)
            if all(x<=i for i,x in enumerate(r)):replies.add(r)
            return
        x,y,k=groups[g]
        if h is None:
            h=k
            p=ends.index(x)
        else:
            h,p=h
        if ends[p]>=y or h==0:
            rec(g+1,None,u+[y]*h,v)
        else:
            for z in range(min(h,v[p])+1):
                w=v[:]
                w[p]-=z
                rec(g,(h-z,p+1),u,w)
    rec(0,None,[],sizes)
    return replies
def target(m,d):
    return tuple(max(x,next(t for t in range(max(0,i+1-d),len(m)+1) if bisect_left(m,t)<=t+d)) for i,x in enumerate(m))
@cache
def cost(m,d):
    step()
    H=sum(i-x for i,x in enumerate(m))
    if d==1 or H==0:return H,()
    M=target(m,d)
    r=after(m,M)
    assert r and all(max((i+1-x for i,x in enumerate(a)),default=0)<=d for a in r)
    q=sum(M)-sum(m)
    b=max((cost(a,d//2)[0],a) for a in r)
    return q+b[0],b[1]
for n in (*range(9,17),20,24,32,64):
    h=n//2
    d=1<<((n-1).bit_length()-2)
    try:
        vals=[cost((0,)*h+(h-k,)*(n-h-k),d)[0] for k in range(h+1)]
    except StopIteration:
        print('guard',n,ops,flush=True)
        break
    val=h*(n-h)+max(vals)
    print(n,val,n*(n-1)//2,vals,ops,flush=True)
    if val>n*(n-1)//2:
        k=vals.index(max(vals))
        m=(0,)*h+(h-k,)*(n-h-k)
        while d>1:
            print('witness',m,target(m,d),cost(m,d),flush=True)
            m=cost(m,d)[1]
            d//=2
        print('last',m,cost(m,1),flush=True)
