from force434 import *
from math import ceil
from itertools import product
def update(ts,names,a,b,u,v,L,res):
    parts={n:paired(t,u,v,L) for n,t in ts.items()}
    for n in sorted(set(map(len,names))):
        other=product_min([p for m,p in parts.items() if m!=n],L)
        t=ts[n]
        for s in names:
            if len(s)!=n:continue
            for i,j in product(range(2),repeat=2):
                local=paired(t,u,v,L,t.bits[s],i,j)
                z=convolve(local,other,L)
                r=res[s,i,j]
                for k,x in enumerate(z):
                    r[k]=max(r[k],-((u*a[k+i]+v*b[k+j]-x)//(u+v)))
def summary(names,res):
    for s in names:
        f=list(accumulate(res[s,0,0],max))
        g=list(accumulate(res[s,1,1][::-1],max))[::-1]
        before=min((max(x,y),k+1) for k,(x,y) in enumerate(zip(f,g)))
        after=min((max(x,y,z,w),k+1) for k,(x,y,z,w) in enumerate(zip(f,g,res[s,0,1],res[s,1,0])))
        print(s,before,after,flush=True)
def main():
    ts,order,L=load()
    a,b=costs(ts,L)
    names=dispute(ts,a,b,Work())
    res=defaultdict(lambda:[0]*len(order))
    for u,v in [(235,111),(3,1),(3,2),(1,1),(5,1)]:
        W=Work()
        try:
            update(ts,names,a,b,u,v,W,res)
        finally:print(u,v,"work",dict(W),dict(L),flush=True)
        summary(names,res)
if __name__=="__main__":main()
