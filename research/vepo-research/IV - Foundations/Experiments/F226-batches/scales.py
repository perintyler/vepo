from math import log,exp,ceil,floor,sqrt
ops=0
def step():
    global ops
    assert ops<200000
    ops+=1
def lower(L,y,t):
    # L = ln b, y = ell_{R-1}(b²)
    step()
    assert y<=2*L and t<=y/4096
    r=floor(y/16)
    assert r>=y/32
    # The total loss from all later exceedance events is bounded using y_{j+1}>=2y_j
    log_tail=.5*(log(32*t)-15*y/16)
    assert log_tail<-10
    assert y/32>=2*t
    logA=r*log(1.5)
    assert logA<=.051*L
    # bad-panel expected mass normalized by b²
    bad=log(2*t)+logA-L
    # Bessel bound normalized by p for a <=2 A/b², q<=4/b and p<=b ln b/32
    cost=log(t)+L+.5*(log(8)+logA-3*L)-log(2)+L/16
    assert max(bad,cost)<-10
    return max(bad,cost),log_tail
largest=-1e100
for i in range(10,73):
    L=2.**i
    y=2*L
    while y>=8192:
        for j in range(1,57):
            t=exp(log(y/4096)*j/56)
            if t>y/4096:t=y/4096
            largest=max(largest,*lower(L,y,t))
        y=log(y)
print('log slack',largest,ops)
for i in range(26,80):
    L=2.**i
    for j in range(1,150):
        t=exp(log(512*log(2*L))+(log(L/4096)-log(512*log(2*L)))*j/149)
        if not 512*log(2*L)<=t<=L/4096:continue
        step()
        f=ceil(512*L/t)
        a=ceil(32*log(32*(1+f)))
        c=ceil(32*(log(32)+2*L))
        assert a<=t/2 and c*2/f<=t/2
print('two batches',ops)
