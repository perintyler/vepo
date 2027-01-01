from math import exp,log1p,fsum,e
def y(u):return -log1p(-u) if u<=.5 else 2+log1p(u-1)
def build(M,n):
    Y=[y((i+.5)/M) for i in range(M)]
    a=fsum(v*(exp((i+1)/M)-exp(i/M)) for i,v in enumerate(Y))
    length=n/(2*a+3)
    d=exp(-.5/M)
    s=0
    steps=[]
    for v in Y:
        t=a+v
        s=t+(s-t)*d
        steps.append((int(s*length),int(t*length)))
        s=t+(s-t)*d
    assert abs(s-a)<1e-9
    return a,[(s,t,x,z) for (s,t),(x,z) in zip(steps,steps[::-1])]
def excess(n,D,x,y):
    s,t,u,v=D
    for l,r in ((s,u),(t,v)):
        if x<l and y<r:return l+r-n
        if x<l:return l-x
        if y<r:return r-y
    return n-t-v
# evaluate all singletons via range-affine updates
def single(n,paths):
    b=[0]*(n+2)
    a=b.copy()
    for s,t,u,v in paths:
        b[0]+=s
        b[s]+=t-s
        b[t]+=n-t-v-t
        a[0]-=1
        a[t]+=1
    best=C=D=0
    for i in range(n+1):
        C+=b[i]
        D+=a[i]
        best=max(best,C+i*D)
    return best/len(paths)
fixtures=[(64,20),(96,36)]
units=sum(3*m*(n+1)**2 for m,n in fixtures)+12*8192+3*12001
assert units<=750000
for m,n in fixtures:
    a,paths=build(m,n)
    p=single(n,paths)
    worst=max(sum(excess(n,D,x,y) for D in paths) for x in range(n+1)
              for y in range(n+1))/m
    assert worst==p
    print(n,m,worst)
n=12000
m=8192
a,paths=build(m,n)
print('a',a,'rate',1/(2*a+3),'uniform',1/7)
w=single(n,paths)
assert w<n/7
print(n,m,w,w/n)
print('units',units)
