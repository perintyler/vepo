import sys,math,itertools
print(sys.version)
c=(math.sqrt(19)-2)/3
u=.25+c*c/20
print(c,u,1/3-c/15)
assert abs(u-(1/3-c/15))<1e-12
weight=2/(2+3*c)
ops=0
for n in list(range(3,38))+[128,512,4096,65536]:
    F=[math.floor(c*x*x/n) for x in range(n+1)]
    assert all(0<=f<=x for x,f in enumerate(F)) and F==sorted(F)
    # Count distinct ordered owner pairs. Extra forced charge when earlier rank < forced
    # at later rank. Earlier owner only is charged for its target.
    pair=n*(n-1)*(n+1)//2+sum(f*(f-1)//2 for f in F[1:])
    triple=sum(n*(n-1)*(n-2)-f*(x-1)*(x-2) for x,f in enumerate(F[:-1]))
    if n<=37:
        total=0
        for a,b in itertools.permutations(range(1,n+1),2):
            ops+=1
            total+=max(a,F[max(a,b)])
        assert total==pair
        force=[n]*(n+1)
        for z in range(1,n+1):force[z]=next((x for x,f in enumerate(F) if f>=z),n)
        total=0
        for a,b,d in itertools.permutations(range(1,n+1),3):
            ops+=1
            total+=max(a,b,force[d])
        assert total==triple
    p=pair/(n*(n-1)*2*n)
    q=triple/(n*(n-1)*(n-2)*3*n)
    ops+=n
    assert abs(p-u)<2/n and abs(q-u)<2/n
    if n in [3,10,37] or n>37:print(n,p,q)
for k in range(1,1601):
    x=k/1600
    best=c*x*x
    def cost(s):
        return weight*s*s/4-(1-weight)*x*x*s/3
    for j in range(k+1):
        ops+=1
        assert cost(j/1600)>=cost(best)-1e-14
assert ops<3000000
print(ops)
