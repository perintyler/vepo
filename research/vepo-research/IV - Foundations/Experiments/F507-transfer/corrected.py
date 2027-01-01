from math import comb,pi
from fractions import Fraction as F
used=0
def charge(n):
    global used
    assert used+n<=600000
    used+=n

def test(h):
    charge(3*(h+1)*(h+2)//2)
    # Use the next even horizon to smooth odd terminal payoffs.
    H=h+h%2
    M={H:[abs(2*j-H)<<H for j in range(H+1)]}
    for t in range(H-1,-1,-1):
        row=M[t+1]
        M[t]=[(a+b)//2 for a,b in zip(row,row[1:])]
        assert all((a+b)%2==0 for a,b in zip(row,row[1:]))
        r=H-t
        V=[((r+(2*j-t)**2)<<(2*H))-x*x for j,x in enumerate(M[t])]
        assert V[t//2:]==sorted(V[t//2:])
    a=M[0][0]
    Q={t:[(x-a)**2 for x in M[t]] for t in range(1,h+1)}
    # Prices in units of 4^H.
    price=F(0)
    steps=0
    while True:
        charge((h+1)*(h+2)//2)
        steps+=1
        for t in range(h,0,-1):
            row=[]
            for j,r in enumerate(Q[t]):
                take=(r<<(h-t),t<<(h-t))
                if t<h:
                    go=(old[j][0]+old[j+1][0],old[j][1]+old[j+1][1])
                    if (go[0]-take[0])*price.denominator>price.numerator*(go[1]-take[1]):
                        take=go
                row.append(take)
            old=row
        value=F(sum(r for r,c in old),sum(c for r,c in old))
        if value==price:break
        assert value>price
        price=value
    b=F(sum(comb(h,j)*M[h][j]*((2*j-h)**2-h) for j in range(h+1)),2**(h+1+H)*comb(h,2))
    rate=value/4**H
    assert rate/b**2>=F(h-1,2)
    print(h,steps,round(float(rate),8),round(float(rate/b**2/h),8))

for h in (4,5,8,15,16,31,32,63,64,127,128,192):
    test(h)
print('limits',1-2/pi,pi/2-1)
print('charged incl replay',used*2)
