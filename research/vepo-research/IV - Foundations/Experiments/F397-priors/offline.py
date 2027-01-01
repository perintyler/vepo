from fractions import Fraction as F
from experiment_gap import experiment_gap
units=0
def charge(k):
    global units
    assert units+k<=600000
    units+=k
def trans(M):return list(map(list,zip(*M)))
def dot(x,y):return sum(i*j for i,j in zip(x,y))
def mul(M,N):return [[dot(x,y) for y in trans(N)] for x in M]
def elim(M,w):
    a=[list(map(F,r)) for r in M]
    rank=0
    charge(len(a)*len(a[0])*w)
    for j in range(w):
        l=next((i for i in range(rank,len(a)) if a[i][j]),None)
        if l is None:continue
        a[l],a[rank]=a[rank],a[l]
        a[rank]=[x/a[rank][j] for x in a[rank]]
        for i in range(len(a)):
            if i!=rank and a[i][j]:
                a[i]=[x-y*a[i][j] for x,y in zip(a[i],a[rank])]
        rank+=1
    return rank,a
def tuples(L):return tuple(map(tuple,L))
for n in range(3,6):
    I=list(range(n))
    t=F(1,8*n*(n+1))
    U=[[0 if i==j else 1 if j==(i+1)%n else
        1-F(2+(i+j)%3,100*n) for j in I] for i in I]
    rank,C=elim([a+[2-int(i==j) for j in I] for i,a in enumerate(trans(U))],n)
    assert rank==n
    C=[r[n:] for r in C]
    K=[[F(int(i!=j),n-1 if i<n else n) for j in I] for i in range(n+1)]
    pts=[]
    for j in range(n):
        charge(30*n**3)
        coef=[1+F(int(i==j)-int(i==0),10) for i in I]
        V=[[x*y for x,y in zip(row,coef)]+[sum(row)/n] for row in C]
        B=[[x/sum(row) for x in row] for row in V]
        p=[sum(row)/sum(map(sum,V)) for row in V]
        pts.append(p)
        A=mul(B,K)
        for i in I:
            A[i][i]-=t
            A[i][(i+1)%n]+=t
        assert min(map(min,A))>0
        g=experiment_gap(tuples(A),tuples(B))
        assert g.loss==t and g.prior==tuple(p) and g.rewards==tuples(U)
        print(n,j,g.loss,g.pivots)
    assert elim(pts,n)[0]==n
    if n==3:
        split=tuples([row[:-1]+[row[-1]/2]*2 for row in A])
        assert experiment_gap(tuples(A),split).loss==0
        assert experiment_gap(split,tuples(A)).loss==0
print('with replay',2*units)
