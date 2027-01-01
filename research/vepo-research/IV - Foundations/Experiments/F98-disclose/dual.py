from adjacent import F,cells,value
from itertools import combinations
def solve(A,b):
    n=len(b)
    M=[list(map(F,row))+[F(y)] for row,y in zip(A,b)]
    for i in range(n):
        j=next((j for j in range(i,n) if M[j][i]),None)
        if j is None: return
        M[i],M[j]=M[j],M[i]
        M[i]=[v/M[i][i] for v in M[i]]
        for j in range(n):
            if i!=j: M[j]=[v-M[j][i]*w for v,w in zip(M[j],M[i])]
    return [row[-1] for row in M]
def dot(x,y): return sum(a*b for a,b in zip(x,y))
used=0
def optimum(m):
    global used
    p=F(m,2*m-1)
    J=range(m+1)
    cols=[[1,(4*j-2*m)**2,value(m,j,0,3)] for j in J]
    rhs=[1,4*m*p, p]
    for I in combinations(J,3):
        assert used+30<=30000
        used+=30
        A=[cols[i] for i in I]
        dual=solve(A,I)
        if dual is None or dual[-1]<0 or any(dot(dual,cols[j])<j for j in J): continue
        w=solve(zip(*A),rhs)
        if min(w)<0: continue
        if any(dot(w,[value(m,j,a,b) for j in I])>p for a,b in cells(m)):continue
        assert dot(w,I)==dot(dual,rhs)
        print(2*m,I,*w,'dual',*dual,'objective',dot(w,I))
        return
    print('open',m)
for m in (3,4,5,6,8): optimum(m)
print('charged',used)
