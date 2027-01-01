from math import comb
from fractions import Fraction as F
used=0
def charge(n):
    global used
    assert used+n<=750000
    used+=n

def trees(h,t=0,s=0):
    # Reward divided by number of leaves of the full tree and h when odd.
    charge(1)
    yield (2**(h-t)*t),2**(h-t)*(s*s if t==h else int(t==h-1)) if h%2 else int(t==h)
    if t<h:
        left=list(trees(h,t+1,s-1))
        right=list(trees(h,t+1,s+1))
        charge(len(left)*len(right))
        for a,b in left:
            for c,d in right:
                yield a+c,b+d

def budget(h):
    return F(h)-(F(comb(h-1,(h-1)//2),2**(h-1)) if h%2 else 0)

for h in (2,3,4):
    values=list(trees(h))
    best=max(F(x,t*(h if h%2 else 1)) for t,x in values if t)
    assert best==1/budget(h)
    print(h,len(values),best)

def check(h):
    # Net continuation value under the conjectured best reward per expected paid vote.
    scale=budget(h)/(h if h%2 else 1)
    top,quadratic={},{}
    for t in range(h,-1,-1):
        charge(t+1)
        for s in range(-t,t+1,2):
            r=(s*s if t==h else int(t==h-1)) if h%2 else int(t==h)
            z=F((s*s-t)**2,4*comb(h,2))*budget(h)
            if t==h:
                top[t,s],quadratic[t,s]=scale*r,z
            else:
                def go(table):
                    return (table[t+1,s-1]+table[t+1,s+1])/2-1
                top[t,s]=max(scale*r,go(top))
                quadratic[t,s]=max(z,go(quadratic))
    assert top[0,0]==0
    return quadratic[0,0]

for h in (3,4,5,6,7,8,12,16,31,32,63,64):
    gain=check(h)
    print(h,round(float(budget(h)),6),round(float(gain),6))
assert check(4)>0
print('charged incl replay',used*2)
