from fractions import Fraction as F
for m in (8,20,100):
    def price(k):return F(5)-F(2*k,3*m)
    loss,k=min((F(x,m)+F(5,3)*(2+F(m-1,m)**x),x) for x in range(m+1))
    print(m,k,float(price(k)-price(m)))
    assert k<m and price(k)-price(m)>F(1,5)
