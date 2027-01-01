from itertools import product
def valid(q):
    p=[0]+[(i-1,i+1,i+2,max(0,i-2))['LABR'.index(x)] for i,x in enumerate(q,1)]
    for x in p:
        for _ in q:x=p[x]
        if x:return False
    return True
def marker(i,n,S):
    return 'L'*(i-1)+''.join('R' if (j-i)%2 else S[j-1][-2] for j in range(i,n+1))
def path(n,S,rob):
    m=lambda i:marker(i,n,S)
    W=['L'*n]
    if rob:W+=['L'*(n-1)+'R']
    W.append(m(n-1))
    for i in range(n-2,0,-1):
        T=m(i)
        if not rob:
            W+=['L'*(i-1)+'A'+T[i:],T]
        else:
            J=list(range(i+1,n+1,2))+list(range(i+2,n+1,2))[::-1]
            for t,j in enumerate(J):
                a=list(W[-1])
                a[j-1]=T[j-1]
                if t==1:a[i-1]='A'
                W.append(''.join(a))
            W.append(T)
    return W+['R'+q[1:] for q in W[-2 if rob else -3::-1]]
units=0
for n in range(3,41):
    S=['LABR']*(n-2)+['LAR','LR']
    for rob in [False,True]:
        W=path(n,S,rob)
        assert W[0]=='L'*n and W[-1]=='R'+'L'*(n-1)
        assert len(W)-1==(n*n+n-2 if rob else 4*n-7)
        assert units+len(W)<=136000
        units+=len(W)
        for p,q in zip(W,W[1:]):
            assert valid(q)
            assert all(abs(r.index(x)-r.index(y))<=1 for r,x,y in zip(S,p,q))
            if rob:
                assert sum(x!=y for x,y in zip(p,q))<=2
                assert all(valid(w) for w in product(*(sorted({x,y}) for x,y in zip(p,q))))
        if n in (3,4,9,40):print(n,rob,len(W)-1)
print('units including replay',2*units)
