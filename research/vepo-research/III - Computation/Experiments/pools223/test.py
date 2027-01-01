import sys,itertools,math
from collections import Counter
print(sys.version)
ops=Counter()
# Each address is a cell of ceil(log2(n+m+2)) bits on the byte tape.
# address -1 is dummy X, -2 dummy Y.
def corpus(n,m):
    X=list(range(n))
    Y=list(range(n,n+m))
    d={}
    w=(n+m+1).bit_length()
    for i in X+Y:
        xb=[j for j in X if j!=i] if i in X else [-1]*(n-1)
        ya=[j for j in Y if j!=i] if i in Y else [-2]*(m-1)
        xa=X if i in Y else [-1]*n
        xc=[j for j in X if j!=i] if i in X else [-1]*(n-1)
        cells=[i,-1,-2]+xb+ya+xa+Y+xc
        d[i]=''.join(format(v+2,'0%db'%w) for v in cells)
    return d,w
def run(n,m,d,w,i,f,b,c):
    T=[]
    raw=set()
    def step(q,j):
        ops['events']+=1
        assert ops['events']<=8000000
        key=(q,d[i][w*j:w*(j+1)])
        k=int(key[1],2)-2
        if q=='F':r=int(((k>=n or k==-2) ^ (k==f or k==b)))
        else:r=int(k==c)
        raw.add((*key,r))
        T.append((q,j*w,w,r))
        return r
    u=3
    v=u+n-1
    a=v+m-1
    t=a+n
    if step('F',0):
        name='B'
        step('F',1)
        for j in range(u,v):step('F',j)
    elif step('Z',0):
        name='C'
        for j in range(t,t+m):step('F',j)
        for j in range(t+m,t+m+n-1):step('Z',j)
    else:
        name='A'
        step('F',2)
        step('Z',1)
        for j in range(v,a):step('F',j)
        for j in range(a,t):step('Z',j)
    return name,tuple(T),raw
def check(n,m):
    d,w=corpus(n,m)
    types={}
    disclosure={}
    for f in range(n):
        for b,c in [(j,None) for j in range(n,n+m)]+[(None,j) for j in range(n) if j!=f]:
            S={}
            for i in d:
                r,T,R=run(n,m,d,w,i,f,b,c)
                assert types.setdefault(r,T)==T
                assert disclosure.setdefault((i,r),R)==R
                assert r==('C' if i==c else 'B' if i==f or (i>=n and i!=b) else 'A')
                S[i]=R|{r}
            allkeys=set.union(*S.values())
            required={f,b} if c is None else {f,c}
            cert=required if c is None else required|{next(j for j in range(n) if j not in required)}
            assert set.union(*(S[j] for j in cert))==allkeys
            for j in required:
                assert set.union(*(v for k,v in S.items() if k!=j))!=allkeys
            assert len(allkeys&set('ABC'))==len(cert)
            ops['cases']+=1
    assert len(types)==3
for n in range(3,14):
    for m in range(2,14):check(n,m)
# enumerate two X positions and individual Y priority
for n in range(3,56):
    total=0
    for f,c,y in itertools.permutations(range(n),3):
        ops['trials']+=1
        total+=(f<c or y<c)
    assert total*3==2*n*(n-1)*(n-2)
assert ops['trials']<=3000000
print(ops)
