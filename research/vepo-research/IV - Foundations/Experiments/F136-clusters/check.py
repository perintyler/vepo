from fractions import Fraction as F
from math import comb
M=8192
g=4*M
N=g*M
L=M-76
S=4*(M-L)
q=F(1,4*M)
p=F(843,625*M)
charge=14*M+S*8+1000
assert charge<150000
assert g*L+S*g//4==N
# separated M disjoint groups, one representative each
u=(1-q)**M
v=(1-p)**M
e=v/(u+v)
assert u+v>1 and e<F(1,4)
# minimize interior ratios and use a tail bound from factorial moments
J=8
assert (L-J)*p*(1-q)>M*q*(1-p)
tail=comb(M,J+1)*q**(J+1)
A=(1-p)**(L+S)/u
B=S*p*(1-p)**(L+S-1)
low=(A*(1-tail)+B)/(1+A+B)
assert low>F(1,4)
print('N',N,'large',L,'quarter',S)
print('separate risk',float(e),'tail upper',float(tail))
print('ratios',float(A),float(B),'lower',float(low))
assert e < F(24999,100000) and low>F(25005,100000)
print('charged',charge)
