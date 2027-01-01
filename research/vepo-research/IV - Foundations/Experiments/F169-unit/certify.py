from fractions import Fraction as F
from itertools import product
count=0
for b in range(2,7):
    for a in range(1,b):
        for l,r,k in product((0,1),(0,1),range(5)):
            prob=F(l*r*k,4)
            size=(2-l)*(2-r)
            bill=F(7*b-8)+3*(a*l+(b-a)*r)+size+F(k*(4-size),4)
            assert bill>=7*b-4+3*b*prob
            count+=1
print('multiaffine corners',count)
