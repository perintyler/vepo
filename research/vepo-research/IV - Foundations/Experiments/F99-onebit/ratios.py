from fractions import Fraction as F
from math import comb as C
for m in (3,4,5):
    def triple(j): return F((m-j)*C(j,2),C(m,3))
    for j in range(m//2+1,m+1):
        print(m,j,F(2*C(m,j)**2,C(2*m,m)),triple(j),triple(m-j),(triple(j)-triple(m-j))/(2*j-m))
