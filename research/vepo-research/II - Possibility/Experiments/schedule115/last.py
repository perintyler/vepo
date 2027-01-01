from chain import *
from operator import and_
from functools import reduce
def stats(f,B):
    rows=[]
    for b in bits(B):
        x=B^b
        f.charge(3*len(f.a))
        low=sum(bool(a&x and n&b) for a,n in zip(f.a,f.b))
        hi=f.cost(x)
        rows.append((low,hi,b.bit_length()))
    return rows
def test(m):
    n=m*2
    edges=[(1<<i)|(1<<j) for i in range(m) for j in range(i)]
    edges+=[(1<<i)|(1<<(i+1)) for i in range(m-1,n-1)]
    f=Family(fixture=([[] for _ in edges],edges,n))
    layer=[len(edges)]*(n+1)
    peak=[0]*(1<<n)
    for x in range(1<<n):
        v=f.cost(x)
        layer[x.bit_count()]=min(layer[x.bit_count()],v)
        if x:peak[x]=max(v,min(peak[x^b] for b in bits(x)))
    assert max(layer)==1 and peak[-1]>=(m*m)//4
    print(m,peak[-1])
if __name__=='__main__':
    for m in range(2,7):test(m)
    for tag in tags:
        f=Chain(tag)
        B=reduce(and_,[b for b in f.new if b.bit_count()>=10])
        rows=stats(f,B)
        print(tag,B.bit_count(),min(rows),min(v for u,v,b in rows),sum(u<min(w for z,w,j in rows) for u,v,b in rows),f.w)
