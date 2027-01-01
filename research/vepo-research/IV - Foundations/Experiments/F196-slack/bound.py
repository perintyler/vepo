from math import comb,log2
def logvolume(n,k):
    global steps
    assert k>=0
    steps+=k+1
    assert steps<400000
    return log2(sum(comb(n,j) for j in range(k+1)))
def seq(t,e,d,b):
    r=b+logvolume(t+e,e+d)
    a=[0.]
    while a[-1]<t-d and len(a)<100:
        m=a[-1]
        c=r+(m*log2(6*t/m) if m else 0)
        if c<=m:break
        a.append(c)
    return len(a)-1 if a[-1]>=t-d else 'never',r
steps=0
for k in (5,10,20,40,80,160,256):
    t=1<<k
    print(k,[(b,e,d,seq(t,e,d,b)) for b,e,d in ((1,0,0),(10,0,0),(1,1,0),(0,1,1))])
for t in range(1,17):
    for m in range(1,t+1):
        assert logvolume(2*t,m)<=m*log2(6*t/m)
assert comb(20,8)>=1<<16
for levels in range(10,51):
    sizes=[1]
    for j in range(levels,0,-1):
        factor=2 if j<=6 else j//2
        sizes.append(sizes[-1]*factor)
    sizes.reverse()
    assert all(s%8==0 for s in sizes[1:7])
    extra=sum(sizes[j]*3//2 if j<=6 else sizes[j]*((1<<(j//2))-1) for j in range(1,len(sizes)))
    t=sum(sizes)
    assert extra<=t
    if levels<=15 or levels%5==0:print(levels,t,round(extra/t,4))
print('steps',steps)
