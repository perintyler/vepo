from math import floor,exp,ceil,log,log2,comb
from itertools import combinations
ops=0
def step():
    global ops
    assert ops<100000
    ops+=1
groups=0
for M in (2**16,2**20,2**22,2**30,2**128,2**512):
    for B in (0,32,1000,M//10,M//4,M//2,M,2*M):
        for R in range(1,9):
            step()
            t=log(M)
            for _ in range(R-1):t=max(1,log(t))
            x=2+max(t,log(M/(B+1)))
            s=M
            n=length=0
            for _ in range(R):
                v=max(1,floor(M*exp(-3*x)))
                assert v<s
                if v==1:break
                bound=ceil(v*(2+log2(s/v)))
                if v<1000:
                    width=(comb(s,v)-1).bit_length()
                    assert width<=bound
                    bound=width
                length+=bound
                s=v
                n+=1
                x=exp(x)
            assert v==1 and length<=B
            groups=max(n,groups)
print('nonterminal packets',groups,ops)
# Small scaled block tests, artificial quantum, partial panels permitted by padding
peak=0
for M,b in ((13,3),(15,5),(14,2)):
    for mask in range(1<<M):
        step()
        S={i for i in range(M) if mask>>i&1}
        groups=0
        size=len(S)
        while S:
            if len(S)<M/b**2:
                groups+=len(S)
                break
            j=ceil(log2(M/len(S)))
            q=max(1,4*b//(j+4))
            g=max(1,M//((1<<j)*q))
            blocks=[set(range(i,M,g)) for i in range(g)]
            assert max(map(len,blocks))<=3*2**j*q
            block=max(blocks,key=lambda z:len(z&S))
            assert len(block&S)>=min(len(S),q)
            S.difference_update(sorted(block&S)[:q])
            groups+=1
        if size:peak=max(peak,groups/(1+size/b*(1+log(M/size))+min(size,M/b**2)))
print('scaled coverage',round(peak,5),ops)
