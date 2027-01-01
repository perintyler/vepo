from math import comb,log,exp,sqrt
units=0
def charge(k):
    global units
    assert units+k<=750000
    units+=k
def triples(n):
    for k in range(n//3+1):
        for j in range(k,(n-k)//2+1):yield n-j-k,j,k
def rate(x):
    lo,hi=0,12
    charge(80)
    for _ in range(80):
        s=(lo+hi)/2
        z=exp(s)
        if x*z/(4+z)+(1-x)*9*z/(1+9*z)<.6:lo=s
        else:hi=s
    return .6*s-x*log((4+z)/5)-(1-x)*log((1+9*z)/10)
C=[0,-log(.1+2*sqrt(.08)),-log(.6)]
I=[rate(1/k) for k in (1,2,3)]
print('C',C,'I',I)
for n,L in [(24,3),(48,6),(96,12),(192,24),(48,24),(96,48),(24,36),(48,72)]:
    A=list(triples(n))
    B=list(triples(L))
    charge((n+1)**2+(len(A)+3)*len(B))
    fail=[]
    for t in range(n+1):
        p=[8**t]
        for j in range(n):
            v=(2*t+72*(n-t)-74*j)*p[j]+18*(n-j+1)*(p[j-1] if j else 0)
            val,r=divmod(v,8*(j+1))
            assert not r and val>=0
            p.append(val)
        assert sum(p)==10**n
        fail.append(sum(p[3*n//5+1:]))
    assert fail==sorted(fail,reverse=True)
    full=hard=total=0
    for i,j,k in B:
        w=comb(L,i)*comb(L-i,j)*(6 if i!=j and j!=k else 1 if i==k else 3)
        a,b,c=8**i,8**j,8**k
        total+=w*(a+b+c)
        def score(t):
            x,y,z=t
            return a*fail[x]+b*fail[y]+c*fail[z]
        full+=w*min(map(score,A))
        hard+=w*min(map(score,[(n,0,0),(n//2,n//2,0),(n//3,)*3]))
    assert total==3*10**L and 0<full<=hard<=total*10**n
    R=[u*L/n+v for u,v in zip(C,I)]
    print(n,L,'rate',round(-log(full/(total*10**n))/n,5),'limit',round(min(R),5),
          'k',1+R.index(min(R)),'equal-list/optimal failure',round(hard/full,5))
print('units with replay',2*units)
