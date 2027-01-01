from math import comb
from fractions import Fraction as F
from itertools import combinations
cost=0
def tick(n):
    global cost
    assert cost+n<=1200000
    cost+=n
def evaluate(n,b,width):
    m=n+b*width
    mask=(1<<n)-1
    N=1<<m
    tick((m+1)*N)
    f=[int((x&mask).bit_count()>=n//4 or
           any(((x>>(n+width*j))&((1<<width)-1))==(1<<width)-1 for j in range(b))) for x in range(N)]
    terms=f.copy()
    for j in range(m):
        for x in range(N):
            if x>>j&1:terms[x]-=terms[x^1<<j]
    a=[x for x,t in enumerate(terms) if t]
    score=[(sum(x>>j&1 for x in a),sum(f[x]!=f[x|1<<j] for x in range(N) if not x>>j&1)) for j in (0,n)]
    assert score[0][0]>score[1][0] and (score[0][1]>score[1][1])==(width==2)
    print(n,b,width,len(a),score,cost)
    # Check arbitrary batches of two. Every completion shares the verdict iff
    # the minimum and maximum completion agree by monotonicity.
    if width==2:
        val=0
        for i,j in combinations(range(m),2):
            tick(4)
            q=(1<<i)|(1<<j)
            cur=sum(f[x]==f[x|(N-1-q)] for x in (0,1<<i,1<<j,q))
            val=max(val,cur)
        assert val==1
for b in (1,2,3):
    for width in (1,2):evaluate(8,b,width)
for n in (16,32,64,128,256,512,1024):
    b=0
    while n*n*3**b>4**b:b+=1
    for t in range(n//8):
        m=n-t
        # Tail counts computed only once per t.
        tick(m+1)
        H=[];v=0
        for i in range(m+1):
            v+=comb(m,i);H.append(v)
        for z in range(t+1):
            tick(1)
            k=n//4-z
            # Influence of one threshold coordinate divided by threshold failure.
            assert 3*comb(m-1,k-1)>H[k-1]
            r=2**m-H[k-1]
            incident=sum(comb(m-1,j) for j in range(k-1,m)) if n<=64 else (r+comb(m-1,k-1))//2
            assert 2*incident>r+1
    fail=F(3,4)**b
    ub=6*(1-fail)+n*fail
    assert ub<=6+F(1,n)
    print('scale',n,b,n//8,float(ub),float(1-F(3,4)**min(n//16,b)),cost,flush=True)
