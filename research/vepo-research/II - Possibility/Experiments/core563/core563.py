from opt559 import *
from exact562 import isolate,bound
from math import prod
def setup():
    p,r,z,N,dual,c,d=init()
    G=groups(p,r,z,c,N)
    assert all(i in set(u for g in G for u in g) for i,v in enumerate(c) if v<0)
    Price=int(N*r.lines[81][0])
    a,b=map(bound,isolate(p,r))
    start=r.lines[81][2]
    end=r.lines[80][2]
    den=r.lines[81][0].denominator
    cap=max(min(a(t)[1],b(t)[1])*den-dual+Price*(t-D) for t in range(start,end+1))
    print('caps',cap/N,(end-start-1)*Price/N)
    return p,r,z,N,dual,c,d,G,cap,Price
def analyze(p,r,z,N,dual,c,d,G,cap,Price):
    w=Work()
    free,fixed,V,R=shrink(p,r,z,c,d,G,cap,w)
    B=list(split(p,V,R))
    print('blocks',Counter(map(len,B)),len(B),sum(1<<len(Q) for Q in B),dict(w))
    for Q in sorted(B,key=len,reverse=True)[:2]:
        print('top',len(Q),Counter(len(C) for C in R if abs(C[0]) in Q))
    if sum(1<<len(Q) for Q in B)<=399000:
        A=list(local(p,r,z,c,d,fixed,V,R,B,w))
        print('product',sum(map(len,A)),prod(map(len,A)).bit_length(),sum(min(q[0] for q in L) for L in A),sum(max(q[0] for q in L) for L in A))
        sums=Counter((h,u) for L in A for h,u,y in L if y)
        print('unique',len(sums),Counter(sums.values()).most_common(6))
    return free,fixed,V,R,B
if __name__=='__main__':
    args=setup()
    for cap in [args[3]//50,args[3]//10,args[3]//2,args[8],args[-1]*66596]:
        print('test',cap/args[3])
        analyze(*args[:8],cap,args[-1])
