from math import log
from collections import Counter
units=0
def charge(n=1):
    global units
    assert units+n<=750000
    units+=n
def power(b,k,n):
    z=1
    while k and z<n:
        charge()
        if k%2:z=min(n,z*b)
        b=min(n,b*b)
        k//=2
    return z
def remaining(n,s,q,R):
    d=max(2,(n+s-1)//s)
    b=n//s
    groups=power(b*d,q//d,n)
    m=(n+groups-1)//groups
    if m>s:return m
    for _ in range(1,R):
        if m==1:break
        arity=n//m+1
        groups=power(arity,q,m)
        m=(m+groups-1)//groups
    return m
def width(n,s,R):
    lo,hi=0,1
    while remaining(n,s,hi,R)>1:lo,hi=hi,hi*2
    while hi>lo+1:
        mid=(lo+hi)//2
        if remaining(n,s,mid,R)>1:lo=mid
        else:hi=mid
    return hi
def concrete(n,s,q):
    d=max(2,(n+s-1)//s)
    b=n//s
    k=q//d
    charge(n*k*4+q)
    classes=Counter()
    loads=[0]*q
    costs=[0]*q
    for i in range(n):
        v=i//d
        word=[]
        for j in range(k):
            shift=0
            if j:
                shift=v%d
                v//=d
            x=j*d+(i+shift)%d
            z=1+v%b
            v//=b
            loads[x]+=1
            costs[x]+=z
            word.append((x,z))
        classes[tuple(word)]+=1
    assert max(classes.values())==remaining(n,s,q,1)
    assert max(loads)<=s and max(costs)<=n
for n in range(2,26):
    for s in range(1,n+1):
        for R in (1,2,3):
            q=width(n,s,R)
            concrete(n,s,q)
            assert remaining(n,s,q,R)==1
for u in (64,256,1024,4096,16384):
    n=2**u
    for R in (1,2,3):
        r=max(2,int(u**(1/(2*R))))
        q=width(n,n//r,R)
        theory=(r*log(n)/(2*log(r)))**(1/R)
        print(u,R,r,q,round(q/theory,3))
print('with replay',2*units)
