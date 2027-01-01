from math import floor,ceil,log,log2,exp,comb
ops=0
def step():
    global ops
    assert ops<270000
    ops+=1
def ell(t,R):
    for i in range(R-1):
        if t<=1:return 1
        t=log(t)
    return max(1,t)
def schedule(t,l,L,a,R):
    # t=log M, l=log b, L=panel quantum scale, a=log M/(B+1)
    step()
    x=2+max(ell(t,R),l-log(L),a)
    cost=min(t,x)
    j=1
    rank=0
    while t-3*x>=log(2):
        rank+=exp(-3*x)*(2+3*x+log(2))/log(2)
        logq=min(x,log(t))
        common=exp(logq+l-t)
        if l>=24*log(2) and log(L)>l/2:
            cost+=common+exp(logq+l-3*x-log(L))*(1+3*x)+exp(logq+l+min(-3*x,-2*l))
        else:
            cost+=exp(logq+l-3*x)
        j+=1
        x=exp(logq)
        assert j<=R
    assert not rank or log(rank)+a<=-log(2)
    return j,cost/(t*exp(l-t)+max(1,ell(t,R),l-log(L),a))
peak=0
longest=0
for t in (log(2),log(3),log(100),8,17,32,64,100,512,1024,8192,10**6,10**10,10**100):
    for l in sorted(set(min(t,u) for u in (0,1,3,10,16,17,18,24,64,100,4096,t/2,t))):
        for L in (1,4,100,4096,10**7,10**12):
            if log(L)>l:continue
            if l>=24*log(2) and log(L)>l/2:
                J=ceil(2*l/log(2))
                assert floor(L/(8*(J+4)))>=1
                assert 2+log2(J+1)+l/log(2)+L/8<=L-1
            for a in (0,1,2,5,10,30,t/2,t):
                if a>t:continue
                for R in range(1,11):
                    j,c=schedule(t,l,L,a,R)
                    peak=max(peak,c)
                    longest=max(longest,j)
print('continuous envelope',longest,round(peak,6),ops)
for m in range(2,221):
    for B in range(m+1):
        for R in range(1,6):
            step()
            x=2+max(ell(log(m),R),log(m/(B+1)))
            s=m
            length=0
            for j in range(R):
                v=max(1,floor(m*exp(-3*x)))
                assert v<s
                if v==1:break
                length+=(comb(s,v)-1).bit_length()
                s=v
                x=exp(x)
            assert v==1 and length<=B
print('integer packets',ops)
