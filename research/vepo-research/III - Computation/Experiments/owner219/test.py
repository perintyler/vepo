import sys,math,itertools
print(sys.version)
c=(math.sqrt(13)-2)/3
u=.25+c*c/12
print(c,u,1/3-c/9)
assert abs(u-(1/3-c/9))<1e-12
weight=2/(2+3*c)
ops=0
for n in list(range(3,38))+[128,512,4096,65536]:
    F=[math.floor(c*x) for x in range(n+1)]
    assert all(0<=f<=x for x,f in enumerate(F)) and F==sorted(F)
    pair=n*(n-1)*(n+1)//2+sum(f*(f-1)//2 for f in F[1:])
    # non-C owner and C have uniform distinct ranks; if second comparison also C then earlier
    hard=sum(n*(n-1)-f*(x-1) for x,f in enumerate(F[:-1]))
    easy=3*n*(n-1)*(n-2)*(n+1)//4
    if n<=37:
        total=0
        for a,b in itertools.permutations(range(1,n+1),2):
            ops+=1
            total+=max(a,F[max(a,b)])
        assert total==pair
        force=[n]*(n+1)
        for z in range(1,n+1):force[z]=next((x for x,f in enumerate(F) if f>=z),n)
        total=minor=0
        for a,b,d in itertools.permutations(range(1,n+1),3):
            ops+=1
            # C comes into forced range by force[d]; earlier contradictions can only accelerate
            total+=max(a,force[d])
            bound=max(a,b,d)
            minor+=bound
            assert max(min(a,force[d]),min(d,F[force[d]]),max(a,b))<=bound
        assert total==hard*(n-2) and minor==easy
    p=pair/(n*(n-1)*2*n)
    q=hard/(n*(n-1)*3*n)
    ops+=n
    assert abs(p-u)<2/n and abs(q-u)<2/n
    if n in [3,10,37] or n>37:print(n,p,q)
for k in range(1,1601):
    x=k/1600
    best=c*x
    def cost(s):
        return weight*s*s/4-(1-weight)*x*s/3
    for j in range(k+1):
        ops+=1
        assert cost(j/1600)>=cost(best)-1e-14
assert ops<3000000
print(ops)
