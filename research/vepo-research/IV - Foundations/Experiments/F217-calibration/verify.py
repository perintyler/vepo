from itertools import product
from math import comb
from fractions import Fraction as F
from functools import cache
ops=0
def step():
    global ops
    assert ops<400000
    ops+=1
def B(n):return comb(n,2)
for k in range(3,25):
    n=B(k+1)
    def U(s):return B(n)-B(n-B(s))
    def g(s):return U(s+1)-U(s)
    def mean(t,f):return F(sum(comb(t,j)*f(j) for j in range(t+1)),1<<t)
    # k fair signs conditioned on total product +1, plus one independent reserve.
    @cache
    def value(left,sign,spare,t,s):
        step()
        if t==0:return F(U(s))
        choices=[]
        if spare:
            choices.append(sum(value(left,sign,False,t-1,s+x) for x in [0,1])/2)
        if left==1:
            choices.append(value(0,1,spare,t-1,s+(sign==1)))
        elif left>1:
            choices.append(sum(value(left-1,sign*x,spare,t-1,s+(x==1)) for x in [-1,1])/2)
        return max(choices)
    optimum=value(k,1,True,k,0)
    baseline=mean(k,U)
    gain=mean(k-1,g)/4
    if k>=11:
        assert baseline+gain==optimum
        for z in range(k-4):
            step()
            assert sum((-1)**sum(bits)*g(z+sum(bits)) for bits in product(range(2),repeat=4))==0
        ticket=int(baseline)+1
        assert baseline<ticket<optimum
    print(k,baseline,optimum,gain,ops)
for h in range(2,10):
    k=1<<(2*h)
    N=4*k
    width=sum(comb(N,j) for j in range(1,h+1)).bit_length()
    assert width<k or h<=3
    step()
    print('limited',h,k,width)
print('units',ops)
