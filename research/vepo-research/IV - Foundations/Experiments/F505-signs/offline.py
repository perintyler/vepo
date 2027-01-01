from math import isqrt,comb
from fractions import Fraction as F
scale=10**160
used=0
def charge(n):
    global used
    assert used+n<=750000
    used+=n

def I(x):
    if type(x)==tuple:return x
    return (x*scale,x*scale)
def add(*args):
    charge(len(args))
    return tuple(sum(I(x)[j] for x in args) for j in (0,1))
def sub(a,b):
    x,y=I(b)
    return add(a,(-y,-x))
def mul(a,b):
    charge(1)
    products=[x*y for x in I(a) for y in I(b)]
    return (min(products)//scale,-((-max(products))//scale))
def div(a,b):
    charge(1)
    u,v=I(b)
    assert u>0
    return mul(a,(scale**2//v,-((-scale**2)//u)))
def sqrt(a):
    charge(1)
    assert a[0]>0
    return (isqrt(a[0]*scale),isqrt(a[1]*scale)+1)
def square(a):return mul(a,a)

def prob(n,s):
    # Exact dyadic at this scale.
    assert scale%2**n==0
    u=0 if abs(s)>n or (s+n)%2 else comb(n,(n+s)//2)*(scale//2**n)
    return u,u

def display(a):
    return (a[0]*10**9//scale,-((-a[1]*10**9)//scale))

f={0:I(0)}
means={0:I(0)}
for h in range(2,25,2):
    q=mul(2,prob(h,h))
    a=add(*(mul(prob(h,x),f[abs(x)]) for x in range(-h+2,h,2)))
    b=add(*(mul(prob(h,x),square(f[abs(x)])) for x in range(-h+2,h,2)))
    d=div(add(sub(h,b),div(square(a),sub(1,q))),mul(q,sub(1,q)))
    f[h]=add(div(a,sub(1,q)),sqrt(d))
    assert f[h][0]>f[h-2][1]
    means[h]=add(a,mul(q,f[h]))
    inner=add(*(mul(prob(h,x),mul((x*x-h)//2,f[abs(x)])) for x in range(-h,h+1,2)))
    upper=square(div(comb(h,2),inner))
    c=div(sub(f[h],means[h]),h*h-h)
    p={}
    failures=[]
    for t in range(2,h,2):
        s=h-t
        rhs=mul(prob(h,s),sub(sub(f[s],means[h]),mul(c,s*s-h)))
        available=prob(t,0)
        for u,w in p.items():
            rhs=sub(rhs,mul(w,mul(prob(h-u,s),sub(f[s],means[h-u]))))
            available=sub(available,mul(w,prob(t-u,0)))
        p[t]=div(rhs,mul(prob(s,s),sub(f[s],means[s])))
        slack=sub(available,p[t])
        for what,z in [('weight',p[t]),('left',slack)]:
            assert z[0]>0 or z[1]<0
            if z[1]<0:failures.append((t,what,display(z)))
    assert bool(failures)==(h==24)
    for t in range(1,h):
        r=h-t
        for s in range(1+(t+1)%2,t+1,2):
            row=[(prob(r,x),f[abs(s+x)]) for x in range(-r,r+1,2)]
            mu=add(*(mul(g,z) for g,z in row))
            var=add(*(mul(g,square(sub(z,mu))) for g,z in row))
            assert var[0]>r*scale
    print(h,display(upper),failures)
print('charged incl replay',used*2)
