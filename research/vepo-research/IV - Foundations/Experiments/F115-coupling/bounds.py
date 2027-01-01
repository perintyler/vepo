from math import log,sqrt,log1p
used=0
def charge(n):
    global used
    assert used+n<=120000
    used+=n
a=log(9/8)
c=1-(8/9)**4
lower=(1-2*c)*a+(c+(1-c)*log1p(-c))/2
print('lower excess',lower)
def value(v,i):
    k=2**i
    charge(k)
    return log(sum(((k-j)//2)*sqrt(k/(k-j-v)) for j in range(k-1))*4/k**2)
lo=hi=0
for i in range(1,13):
    k=2**i
    N=max(1,4096//k)
    l=sum(value(j/N,i) for j in range(N))/N
    u=l+(value(1,i)-value(0,i))/N
    lo+=l/k
    hi+=u/k
print('interleaving',lo,hi+14*log(2)/8192)
def contribution(order,w):
    if len(order)<=1:return 0
    a,b=order[::2],order[1::2]
    charge(len(a)*len(b))
    return (log(sum(w[min(i,j)] for i in a for j in b))+
            contribution(a,w)+contribution(b,w))
x=list(range(8))
y=[7,6,5,4,3,1,2,0]
s=0
for m in range(256):
    v=(m+.5)/256
    w=[sqrt(8/(8-j-v)) for j in range(8)]
    s+=max(0,contribution(x,w)-contribution(y,w))
print('bottom improvement sample',s/(256*8))
print('charged',used)
