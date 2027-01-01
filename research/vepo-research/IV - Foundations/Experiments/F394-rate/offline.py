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
for n in range(3,7):
    I=list(range(n))
    t=F(1,2*n*(n+1))
    for s in (0,1):
        charge(20*n**3)
        U=[[0 if i==j else 1 if j==(i+1)%n else
            1-F(2+(s+i+j)%3,100*n) for j in I] for i in I]
        rank,C=elim([a+[2-int(i==j) for j in I] for i,a in enumerate(trans(U))],n)
        assert rank==n
        C=[r[n:] for r in C]
        for row in C:row.append(sum(row)/n)
        assert min(map(min,C))>0
        K=[[F(int(i!=j),n-1 if i<n else n) for j in I] for i in range(n+1)]
        B=[[x/sum(row) for x in row] for row in C]
        p=[sum(row)/sum(map(sum,C)) for row in C]
        A=mul(B,K)
        eq=[]
        for i,(col,k) in enumerate(zip(trans(B),K)):
            tie=[j for j in I if k[j]]
            values=[dot([z*w for z,w in zip(p,col)],v) for v in trans(U)]
            assert tie==[j for j,v in enumerate(values) if v==max(values)]
            for j in tie[1:]:
                eq.append([col[r]*(int(a==j)-int(a==tie[0])) for r in I for a in I])
        rank,_=elim(eq,n*n)
        assert rank==n*n-n-1
        for i in I:
            A[i][i]-=t
            A[i][(i+1)%n]+=t
        assert min(map(min,A))>0
        print(n,s,t,rank)
        if n<=4:
            g=experiment_gap(tuples(A),tuples(B))
            assert g.loss==t and g.prior==tuple(p) and g.rewards==tuples(U)
            print('verified pivots',g.pivots)
            if n==3 and s==0:assert experiment_gap(tuples(B),tuples(B)).loss==0
print('with replay',2*units)
