from force434 import *
from slice417 import flood,inverse
from bisect import bisect_right

WEIGHTS=[(1,0),(0,1),(235,111),(3,2),(3,1),(1,1),(5,1)]
def outside(ts,n,L):
    return {(u,v):product_min([local(t,u,v,L) for m,t in ts.items() if m!=n],L)[::-1] for u,v in WEIGHTS}

def guard(a,b,O,d,i,p,q):
    tables=[]
    for (u,v),row in O.items():
        z=[z-u*a[-1-i-j-p]-v*b[-1-i-j-q] for j,z in enumerate(row[:d+1-i-max(p,q)])]
        r,g=inverse(z)
        tables.append((u,v,r,g))
    def good(A,B,h,counts=-1):
        for u,v,r,g in tables:
            counts&=g[bisect_right(r,(u+v)*h-u*A-v*B)]
            if not counts:break
        return counts
    return good
def project(t,a,b,O,d,h,edges,L):
    d=min(len(a)-1,d)
    link={x:[] for x in bits(t.opt)}
    init=t.old^t.opt
    start=[]
    for j,terms in enumerate(t.roots):
        u,v=t.mass[0]
        for m,values in terms:
            for x in bits(m):link[x].append((j*2,m,values))
            z=values[init&m]
            u+=z[0][0]
            v+=z[-1][1]
        start.extend([u,v])
    def cost(x,vec):
        return (min(vec[::2]),min(vec[1::2])) if x!=init else (0,0)
    states={0:[1,start]}
    far=-1
    for i in range(min(t.opt.bit_count(),d)+1):
        test=guard(a,b,O,d,i,0,0)
        alive={}
        for x,(seed,w) in states.items():
            if not seed:continue
            A,B=cost(x,w)
            valid=test(A,B,h)
            if valid&seed:
                c=flood(seed,valid)
                alive[x]=c,w,A,B
                far=max(far,i+c.bit_length()-1)
                if far==d:return far
        if not alive:break
        L.charge("alive",len(alive))
        if edges:
            ab=guard(a,b,O,d,i,0,1)
            ba=guard(a,b,O,d,i,1,0)
        states={}
        for x,(counts,w,A,B) in alive.items():
            for bit in bits(t.opt^x):
                L.charge("edges",1)
                y=x^bit
                if y not in states:
                    L.charge("masks",1,200000)
                    v=w[:]
                    L.charge("changes",len(link[bit]))
                    for j,m,values in link[bit]:
                        l=values[(init^x)&m]
                        r=values[(init^y)&m]
                        v[j]+=r[0][0]-l[0][0]
                        v[j+1]+=r[-1][1]-l[-1][1]
                    states[y]=[0,v]
                c=counts
                if edges:
                    f,g=cost(y,states[y][1])
                    c=ab(A,g,h,c)
                    if c:c=ba(f,B,h,c)
                states[y][0]|=c
    return far
def main():
    ts,order,L=load()
    a,b=costs(ts,L)
    O=outside(ts,6,L)
    print("work",ts[6].opt.bit_count(),dict(L),flush=True)
    for h in [600,620,650]:
        for edges in [True,False]:
            W=Work()
            try:far=project(ts[6],a,b,O,100,h,edges,W)
            except OverflowError:far="cap"
            print(h,edges,far,dict(W),flush=True)
if __name__=="__main__":main()
