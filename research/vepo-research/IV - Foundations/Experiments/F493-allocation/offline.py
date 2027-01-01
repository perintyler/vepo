from math import prod,comb
from fractions import Fraction as F
used=0
def charge(n):
    global used
    assert used+n<=750000
    used+=n

def challenge(h,k,a,labeled):
    d=k if labeled else k//2
    g=[F(0),F(1,4*d)]+[F(i,d) for i in range(1,d+1)]
    t=[u*u for u in g]
    charge(len(t)**2)
    w=[1/prod(u-v for v in t if v!=u) for u in t]
    total=sum(abs(z) for z in w)/2
    atoms=[]
    for z,u in zip(w,t if labeled else g):
        weights=(max(z,0)/total/2,max(-z,0)/total/2)
        if labeled:atoms.append((u*a,*weights))
        else:
            for sign in (-1,1):
                atoms.append((sign*u*a,weights[0]/2,weights[1]/2))
    atoms.append((F(0),F(1,2),F(1,2)))
    assert a*a*h<=F(k,256)
    assert k<h
    peak=[0,0]
    counts=[0,0]
    for n in range(h):
        charge((n+1)*len(atoms)*2)
        for j in range(n+1):
            rare=int(a*abs(2*j-n)>F(k,16))
            counts[rare]+=1
            accum=[(z,(1+z)**j*(1-z)**(n-j),p,q) for z,p,q in atoms]
            def mean(index):
                return (sum(z*r*atom[index] for z,r,*atom in accum)
                        /sum(r*atom[index] for z,r,*atom in accum))
            diff=abs(mean(0)-mean(1))/a
            if n<k:assert diff==0
            if not rare:assert diff<=32*F(3,5)**k
            peak[rare]=max(peak[rare],diff)
    print(h,k,labeled,counts,[float(v) for v in peak])
for label in (False,True):
    challenge(32,8,F(1,32),label)
    challenge(72,8,F(1,48),label)
    challenge(64,16,F(1,32),label)
print('charged incl replay',used*2)
