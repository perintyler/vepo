from math import comb, log, log2
loops=30*9999
triples=sum(1 for n in range(2,101) for d in range(2,9) for r in range((n+d-1)//d,n//(d-1)+1))
weights=sum(range(1,129))
precompute=800
assert triples+precompute<=70000 and weights<=8960 and loops+triples+weights+precompute<=380000
print('reserved',loops,triples,weights,precompute)
cnt=0
def tick():
    global cnt
    assert cnt<380000
    cnt+=1
def B(h,k):return comb(h,(k+1)//2)*comb(h,k//2)
A={}
for step in range(1,9):
    A[0,step]=0
    for h in range(1,101):
        tick()
        A[h,step]=0 if h<step else A[h-step,step]+2*sum(B(h,i) for i in range(1,step+1))
for d in range(2,9):
    ratios=[]
    for n in range(2,101):
        for r in range((n+d-1)//d,n//(d-1)+1):
            tick()
            s=n-(d-1)*r
            h=d*s
            assert 0<=s<=r and h+(r-s)*(d-1)==n
            work=A[n,d-1]-A[h,d-1]+A[h,d]
            ratios.append(work/(n**d+s**(d+1)))
    print('peel',d,len(ratios),round(min(ratios),6),round(max(ratios),6))
lam=log(1.25)
for h in range(1,129):
    t=(h*79+7)%h
    def bound(k):return (k-t)*lam+k*log((k+1)/(2*h))
    for k in range(1,h+1):
        tick()
        assert B(h,k)==B(h,2*h-k)
        if k<=t:continue
        assert (k-t)*lam-log(B(h,k))<=bound(k)+1e-10
        assert bound(k)<=max(bound(t+1),bound(h))+1e-10
c,beta=1,.5
for r in range(2,10001):
    lo,hi=0.,.5
    for _ in range(30):
        tick()
        a=(lo+hi)/2
        if -a*log2(a)-(1-a)*log2(1-a)<(1-2*a)*c:lo=a
        else:hi=a
    slope=log2((1-a)/a)
    beta=1-slope*(1-beta)/(slope+2*c)
    c=(1-2*a)*c
    if r in [2,10,100,1000,10000]:
        print('iterate',r,*(round(v,6) for v in (a,c,beta,2*r*c/log2(r))))
assert cnt==loops+triples+weights+precompute
print('count',cnt)
