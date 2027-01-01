def rows(n):
    return [[j for j in (i-1,i+1,i+2,max(0,i-2)) if j<=n] for i in range(1,n+1)]

# Represent by (one-based index, symbol). Last module lacks A and B,
# penultimate lacks B. The n=3 path is checked independently.
def extend(n,P):
    Q=[(n+1,'R')]
    for i,s in P:
        if i==n and s=='R' and len(Q)==1:
            Q.append((n,'A'))
        if i==n and s=='L':
            Q.append((n,'A'))
        elif i==n-1 and s=='A':
            if all(j!=n-1 for j,_ in Q):Q.append((i,'A'))
            Q.extend([(n+1,'L'),(i,'B')])
        elif i==n-1 and s in ('R','L'):
            if s=='L':Q.append((i,'A'))
            Q.extend([(i,s),(n+1,'R')])
        else:Q.append((i,s))
    return Q+[(n,'L'),(n+1,'L')]
P=[(3,'R'),(2,'A'),(2,'R'),(3,'L'),(1,'A'),(1,'B'),(1,'R'),
   (3,'R'),(2,'A'),(2,'L'),(3,'L')]
units=0
for n in range(3,51):
    assert len(P)==n*n+3*n-7
    assert units+len(P)<=135000
    units+=len(P)
    states=['']+['LABR']*(n-2)+['LAR','LR']
    cur=['L']*(n+1)
    dest=[0]+list(range(n))
    A=rows(n)
    for i,s in P:
        assert abs(states[i].index(s)-states[i].index(cur[i]))==1
        cur[i]=s
        dest[i]=A[i-1][states[i].index(s)]
        x=i
        for _ in range(n):x=dest[x]
        assert x==0
    assert cur[1:]==['R']+['L']*(n-1)
    if n in (3,4,9,50): print(n,len(P))
    P=extend(n,P)
print('units with replay',2*units)
