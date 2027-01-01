from itertools import combinations
from math import log2,comb,ceil
ops=0
def step():
    global ops
    assert ops<190000
    ops+=1
def shape(M,L,v):
    j=0
    while (M+(1<<j)-1)>>j>v:j+=1
    s=(M+(1<<j)-1)>>j
    q=L//(4*(j+4))
    assert q>0
    g=max(1,s//q)
    return j,q,g
for b in (3,4):
    M=b*b
    L=16*b if b==3 else 14*b
    panels=set()
    for v in range(1,M+1):
        j,q,g=shape(M,L,v)
        for r in range(g):
            panels.update(sum(1<<i for i in S) for S in combinations(range(r,M,g),q))
    for S in range(1,1<<M):
        step()
        left=S
        t=0
        while left:
            v=left.bit_count()
            j,q,g=shape(M,L,v)
            best=max(([i for i in range(r,M,g) if left>>i&1] for r in range(g)),key=len)
            D=sum(1<<i for i in best[:q])
            assert D.bit_count()==min(v,q) and any(D&p==D for p in panels)
            left^=D
            t+=1
        assert t<=1+sum(1/shape(M,L,i)[1] for i in range(1,S.bit_count()+1))+1e-8
    print('tiny',b,L,len(panels),ops)
for h in (18,20,24,30,40):
    b=1<<h
    M=b*b
    for x in (h//2,h-2,h):
        L=1<<x
        J=2*h
        upper=0
        for j in range(J+1):
            step()
            s=M>>j
            j1,q,g=shape(M,L,s)
            assert j==j1 and 1<=q<=b
            largest=(M+g-1)//g
            assert q<=largest<=3*(1<<j)*q
            upper=max(upper,log2(g)+q*(j+4))
        total=upper+log2(J+1+b)
        assert total<L
        print('sizing',h,x,round(total/L,3),ops)
