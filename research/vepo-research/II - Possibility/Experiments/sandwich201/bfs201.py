from cost201 import *
from collections import deque
for n in range(1,9):
    for m in range(1,10-n):
        a=(1<<n)-1
        full=(1<<(1+n+m))-1
        header=((1<<m)-1)<<(n+1)
        moves=[(1,full)]
        for j in range(n):
            b=2<<j
            moves.append((b|1,b|header))
        for j in range(m):
            b=1<<(n+1+j)
            moves.append((b|2*a|1,b))
        def code(x):
            if not x:return -1
            return (x>>1).bit_count()
        for s in range(-1,n+m+1):
            start=(1<<(s+1))-1
            d={start:0}
            q=deque([start])
            while q:
                x=q.popleft()
                for lo,hi in moves:
                    W.charge('bfs',2,5000000)
                    for y in (x|lo,x&~hi):
                        if y not in d:d[y]=d[x]+1;q.append(y)
            assert len(d)==2**n+2**m and sum(d.values())==mean(n,m,s),(n,m,s)
            for y,k in d.items():
                t=code(y)
                expected=int(s!=-1) if t<0 else middle(n,s,t,(start&y&(2*a)).bit_count()) if t<=n else upper(n,s,t-n,(start&y&header).bit_count())
                assert expected==k,(n,m,s,y,k,expected)
                W.charge('goals',1)
print(W)
