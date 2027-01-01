from fractions import Fraction as F
from math import comb
used=0
def charge(n):
    global used
    assert used+n<=750000
    used+=n
def atan(x,n):
    charge(n)
    return sum(F((-1)**i,(2*i+1)*x**(2*i+1)) for i in range(n))
def pi(n):
    return 16*atan(5,n)-4*atan(239,n+1)

# r(j)/a = pi*j*C(2j,j)/4**j at integer j>=1.
lower=pi(60)
upper=pi(61)
assert lower<upper
scale=10**68
def floor(u):return (u*scale)//1
def ceil(u):return -floor(-u)
def phi(j):
    charge(10)
    if not j:return floor(lower/2-1),ceil(upper/2-1)
    v=F(j*comb(2*j,j),4**j)
    choices=[(p/2-1)*(2*j-1)/(p*v-1) for p in (lower,upper)]
    return floor(min(choices)),ceil(max(choices))
def diff(a,b):return a[0]-b[1],a[1]-b[0]
f=[phi(j) for j in range(66)]
assert f[1][0]<=scale<=f[1][1]
for j in (0,1,2,4,16,64):
    print(j,float(F(f[j][0],scale)))
for rows in ([diff(b,a) for a,b in zip(f,f[1:])],
             [(diff(f[j],f[0])[0]//j, -(-diff(f[j],f[0])[1]//j)) for j in range(1,len(f))]):
    for i in range(len(rows)):
        charge(2*len(rows))
        assert all(a>0 for a,b in rows)
        rows=[diff(a,b) for a,b in zip(rows,rows[1:])]
print('positive differences through 64')
print('charged incl replay',used*2)
