from math import comb,sqrt,log2
from fractions import Fraction as F
units=0
for L in [1,2,3,4,8,16,32,64,128,256,512]:
    terms=comb(L+2,2)
    assert units+terms<=750000
    units+=terms
    t=e1=e2=0
    for i in range(L+1):
        v=comb(L,i)
        for j in range(L+1-i):
            a,b,c=sorted((8**i,8**j,8**(L-i-j)))
            t+=v*(a+b+c)
            e1+=v*(a+b)
            e2+=v*a
            v=v*(L-i-j)//(j+1)
    assert t==3*10**L
    assert 0<e2<e1<t
    if L==1:
        assert F(e1,t)==F(1,5) and F(e2,t)==F(1,10)
    print(L,round((e1/t)*sqrt(L)/(.1+2*sqrt(.08))**L,6),round((e2/t)*L/.6**L,6))
for p in [(.8,.1,.1),(.5,.5,0)]:
    print('bits',round(log2(3)+sum(a*log2(a) for a in p if a),6),'list',p[0],sum(p[:2]))
print('units with replay',units*2)
