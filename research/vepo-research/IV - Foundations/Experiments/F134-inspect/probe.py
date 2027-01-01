from fractions import Fraction as F
from inspection import plan, partition
charge=0
for b,n,p in [(2,3,F(1,2)),(8,4,F(1,2)),(24,8,F(1,4)),(16,6,F(1,4))]:
    for r in range(1,4):
        charge+=2*(r+1)*b*b*n+5*b*n+2*n*n*r
        assert charge<150000
        w=partition(n,r)
        x=plan(b,w,p)
        print(b,n,r,w,x.threshold,x.cap,float(x.false_alarm),float(x.worst_miss))
print('charged',charge)
