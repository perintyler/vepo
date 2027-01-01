from math import comb
from fractions import Fraction as Q
used=0
def charge(q=1):
    global used
    assert used+q<=850000
    used+=q
for m,w in ((9,3),(11,3),(13,4)):
    M=1<<m
    r=m//2
    b=(m-1)//w
    spare=M>>1
    heads=[((1<<(w-1))-1)<<(w*i) for i in range(b)]
    tails=[1<<(i*w+w-1) for i in range(b)]
    def decide(y):
        return any((y&(h|t))==h|t for h,t in zip(heads,tails))
    def omit(y):
        live=[t for h,t in zip(heads,tails) if y&h==h]
        return live[0] if y&M and len(live)==1 else spare
    def density(z):
        y=z%M
        return 1+(-1)**(y.bit_count()-r if y.bit_count()>=r else r-y.bit_count())*(1-int(z>=M and decide(y)))
    law=[density(z) for z in range(2*M)]
    charge(2*M)
    assert min(law)>=0 and sum(law)==2*M
    T=[]
    for i in range(m):
        a=1<<i
        charge(M)
        T.append(Q(sum(abs(law[x]+law[x|a]-2) for x in range(2*M) if x&a==0),4*M))
    assert max(T)==Q(1,2**(w+2))*(1-Q(1,2**w))**(b-1)
    C=comb(m,r)
    F=G=fixed=known=informed=0
    for z,p in enumerate(law):
        charge(2)
        if z>=M and (z%M).bit_count()==r and decide(z):
            F+=1
            G+=omit(z)!=spare
        j=omit(z)
        assert j==omit(z^j)
        fixed+=p*((z%M).bit_count()==r)
        known+=p*((z&~spare).bit_count()==r)
        informed+=p*((z&~j).bit_count()==r)
    assert fixed==4*C-F and known==2*C and informed==2*C-G
    extra=Q(fixed+known-2*informed-2*C,4*M)
    assert extra==Q(2*G-F,4*M)>0
    print(m,w,b,F,G,max(T),extra,extra/max(T))
print("units",used)

