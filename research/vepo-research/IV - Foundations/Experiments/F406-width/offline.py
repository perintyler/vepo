from math import comb,log
calls=0
def step(q,L,C):
    global calls
    if not q:return C
    assert q<=10000 and L.bit_length()<=4096
    def binom(n,k):
        global calls
        assert calls<50000
        calls+=1
        return comb(n,k)
    lo,hi=0,1
    while C*binom(q+hi,q+1)<=L:lo,hi=hi,2*hi
    while hi>lo+1:
        t=(lo+hi)//2
        if C*binom(q+t,q+1)<=L:lo=t
        else:hi=t
    return C*binom(q+lo,q)+q*(L-C*binom(q+lo,q+1))//(lo+1)
def c(x):return x/((1+x)*log(1+x)-x*log(x))
for n in (16,64,256,1024):
    L=2**n
    print('bits',n)
    for x,y in ((2,1),(1,.5),(.8,.4),(.5,.1)):
        a,b=round(c(x)*log(L)),round(c(y)*log(L))
        u=step(a,L,step(b,L,1))
        v=step(b,L,step(a,L,1))
        print(x,y,a,b,'observed',round(u/v,5),'limit',round(c(x)*min(2,1+y)/(c(y)*min(2,1+x)),5))
    # Budgets expressed in bits, so critical width for round two is n/2.
    for z in (0.75,1,1.25,2):
        w=round(z*n)
        opt=max((step(w-b,L,step(b,L,1)),b) for b in range(0,w+1,max(1,n//16)))
        print('total/bit',z,'second/bit',opt[1]/n,'capacity',round(opt[0]/(n*L),5),'limit',max(z/2,z-.5))
print('including replay',2*calls)
