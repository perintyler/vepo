from collections import Counter
from itertools import product
from math import log,comb,ceil
ops=0
for panels in (((0,1),(2,3),(4,0)),((0,1),(1,2),(2,3),(3,4),(4,0))):
    M,b,T,r,A=5,2,6,3,2
    K=len(panels)
    s=ceil(T/r)
    union=Counter()
    actual=stopped=retained=0
    total=4**T*T**s
    assert ops+total+4**T<=360000
    ops+=total+4**T
    for hist in product(range(4),repeat=T):
        N=[0]*M
        L=[1]*M
        Y=[1]*M
        score=[0]*M
        chosen=[]
        for t,word in enumerate(hist):
            q=max(panels,key=lambda z:(sum(score[i] for i in z),(z[0]+t)%M))
            chosen.append(q)
            for j,i in enumerate(q):
                x=2*(word>>j&1)-1
                score[i]+=x
                Y[i]*=1+x/2
                if L[i]<A and N[i]<r:
                    L[i]*=1+x/2
                    N[i]+=1
        actual+=sum(n*y for n,y in zip(N,Y))*T**s
        clipped=sum(n*y for n,y in zip(N,L))
        stopped+=clipped*T**s
        here=0
        for draws in product(chosen,repeat=s):
            subset=frozenset().union(*draws)
            union[subset]+=1
            here+=sum(L[i] for i in subset)
        assert here*2*r>=clipped*T**s
        retained+=here
    entropy=sum(n/total*log(total/n) for n in union.values())
    assert actual==stopped<=retained*2*r
    assert retained/total<=2*b*s+2*A*entropy
    assert len(union)<=comb(K+s-1,s)
    print(K,len(union),round(entropy,6),actual/total,retained/total,ops)
