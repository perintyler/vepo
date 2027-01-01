from cost201 import *
# -1 empty, 0..n nonempty b plus middle subset, n+1+s contains q and s tops
def transition(n,x,y,both):
    if y==-1:return int(x!=-1)
    if y<=n:return middle(n,min(x,n+1),y,both)
    k=y-n-1
    if x<=n:return max(1,k)
    return min(x-n-1+k-2*both,1+max(1,k))
def aggregate(n,m,x):
    v=int(x!=-1)
    for start,width,k in [(0,n,x if 0<=x<=n else 0),(n+1,m,max(0,x-n-1))]:
        W.charge("sums",(k+1)*(width-k+1),4000000)
        for i,u in enumerate(binom(k)):
            for j,w in enumerate(binom(width-k)):
                v+=u*w*transition(n,x,start+i+j,i)
    return v
def check(n,m):
    q=1<<(n+1)
    U=(q<<(m+1))-1
    P=[(1,U)]+[(1|b,b|(U^ (q-1))) for b in [2<<i for i in range(n)]]
    P.append((q*2-1,U^(q-1)))
    for i in range(m):
        b=2*q<<i
        P.append((b|(q*2-1),b))
    from collections import deque
    for x in range(-1,n+m+2):
        start=(1<<(x+1))-1
        dist={start:0}
        todo=deque([start])
        while todo:
            z=todo.popleft()
            W.charge("bfs",len(P)*2,4000000)
            for lo,hi in P:
                for y in (z|lo,z&~hi):
                    if y not in dist:dist[y]=dist[z]+1;todo.append(y)
        assert len(dist)==2**n+2**m+1
        for y,c in dist.items():
            a=y.bit_count()-1
            both=(y&start&(U^(2*q-1) if y&q else q-2)).bit_count()
            assert transition(n,x,a,both)==c,(x,y,c)
        assert sum(dist.values())==aggregate(n,m,x)
if __name__=='__main__':
    for n in range(1,8):
        for m in range(1,9-n):check(n,m)
    for n in (32,225,226,227,252,737):
        m=2
        a=[aggregate(n,m,x)for x in (n//2,n+2,n+3)]
        N=1+2**n+2**m
        print(n,[(j-a[0])/N for j in a])
    print(W)
