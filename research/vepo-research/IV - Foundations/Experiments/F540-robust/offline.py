def mask(n): return (1<<n)-1
def cost(m,X,Y,A,B):
    # zero-based coordinates, A/B restricted to first queries
    if A.bit_length()>(B&-B).bit_length()-1 and B: return (X.bit_count()+Y.bit_count())
    force_a=(mask(m)^((B&-B)-1))&~X if B else 0
    force_b=mask(A.bit_length())&~Y
    free_a=mask(m)&~(X|force_a)
    free_b=mask(m)&~(Y|force_b)
    live_a=free_a&-(free_b&-free_b)
    live_b=free_b&mask(free_a.bit_length())
    return (X|force_a|live_a).bit_count()+(Y|force_b|live_b).bit_count()
def prices(k,X,Y):
    blocks=[mask(k)<<(k*i) for i in range(3)]
    return [cost(3*k,X,Y,X&a,Y&b) for a in blocks for b in blocks]
def robust(m,X,Y):
    return max(cost(m,X,Y,0,0),m+X.bit_count(),m+Y.bit_count())

def plan(k,p):
    if p==k: return 0,mask(k)<<(2*k),mask(k)
    M,P=k-p+2,p-2
    assert 3<=M<=2*P
    H=(M+4)//3
    G=max((M+7)//4,M-P+1)
    if H<=G:
        h=H
        x=M//2
        y=M-x
        v=k-max(1,x+1-h)
    else:
        h=G
        x=h-1
        y=M-x
        v=k
    u=k-max(1,y+1-h)
    assert 0<u<=k and 0<v<=k and 1<=min(x,y)<=max(x,y)<=P
    X=(mask(v)<<(3*k-v))|(mask(x)<<(2*k-x))|(1<<(k-1))
    Y=mask(u)|(mask(y)<<k)|(1<<(2*k))
    return h,X,Y

units=10*sum(((m+2)*2**(m-1))**2 for m in range(1,6))+12*10*sum(k for k in range(1,81))+5000
assert units<=750000
for m in range(1,6):
    for X in range(1<<m):
        for Y in range(1<<m):
            a=[0]+[1<<i for i in range(m) if X>>i&1]
            b=[0]+[1<<i for i in range(m) if Y>>i&1]
            assert robust(m,X,Y)==max(cost(m,X,Y,i,j) for i in a for j in b)
for k in range(1,81):
    row=[]
    for p in range(min(k,(k+2)//3+2),k+1):
        h,X,Y=plan(k,p)
        assert robust(3*k,X,Y)==4*k+h
        assert max(prices(k,X,Y))<=3*k+p
        row.append((p,h))
    if k in (5,6,10,15,30,60): print(k,row)
print("units",units)
