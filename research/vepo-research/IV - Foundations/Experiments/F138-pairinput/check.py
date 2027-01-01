from fractions import Fraction as F
from math import comb
M,L,S=5400,4900,1000
q,p=F(1,21600),F(1,4000)
charge=20*M+1800
assert charge<180000
u=(1-q)**M
v=(1-p)**M
assert u+v>1 and v/(u+v)<F(1,4)
assert 2*L+S==2*M
j=8
Q=q/(1-q)
P=p/(1-p)
height=(1-p)**(L+S)
B=height*S*P/(u*u*(2*M)*Q)
A=height/u-B*u
assert min(A,B)>0
for i in range(j+1):
    x=comb(L,i)*P**i
    y=comb(M,i)*Q**i
    z=comb(2*M,2*i)*Q**(2*i)
    z1=comb(2*M,2*i+1)*Q**(2*i+1)
    assert height*x>=A*u*y+B*u*u*z
    assert height*x*S*P>=B*u*u*z1
ta=comb(M,9)*q**9
tb=comb(2*M,18)*q**18
risk=(A*(1-ta)+B*(1-tb))/(1+A+B)
print('separate',float(v/(u+v)),'coeff',float(A),float(B),'dense',float(risk))
assert risk>F(1,4)
print('charged',charge)
