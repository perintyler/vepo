from functools import cache
@cache
def A(n,d,k):
    if n<=k or d==0:return 0
    if k==1:return n-1
    return min(max(q-1+A(n-q,d-1,k),A(n-q,d,k-1)) for q in range(1,n+1))
@cache
def solve(n,d,k):
    if not n:return (0,0)
    if not d:return (0,n)
    if n<=k:return (0,1)
    if k==1:return (n-1,n)
    return min((max(q-1+solve(n-q,d-1,k)[0],solve(n-q,d,k-1)[0]),q) for q in range(1,n+1))
def play(n,d,k,mask):
    active=list(range(n))
    extra=0
    success=0
    pending=[]
    while active:
        q=solve(len(active),d,k-success)[1]
        for j,x in enumerate(active[:q]):
            if mask>>x&1:
                pending.extend(active[:j])
                active=active[j+1:]
                extra+=j
                d-=1
                break
        else:
            active=active[q:]
            pending=[]
            success+=1
    if pending:success+=1
    assert success<=k
    return extra
runs=0
for n in range(1,11):
    for d in range(n+1):
        for k in range(1,n+1):
            worst=0
            for m in range(1<<n):
                if m.bit_count()<=d:
                    runs+=1
                    worst=max(worst,play(n,d,k,m))
            assert worst==A(n,d,k)
print('replay',runs)
for d in range(33):
    for n in range(1,111):
        g=max(h for h in range(n+1) if h+sum(min(i,d) for i in range(1,h-1))<=n)
        assert n-g==A(n,d,2),(n,d,g)
print('formula OK')

