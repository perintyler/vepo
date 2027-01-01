from radius259 import *
S,A,L,R=inputs252()
w=Work()
V,D,H=paired(L,R,A,w,True)
g=Graph(D,H,True,None,w)
C=g.close(D,list(range(len(D))))
P={i for i,c in enumerate(C)if L[i]&~union(1<<V[i][j][0]for j in indices(c)) or (not L[i]&R[i] and R[i].bit_count()>1)}
print('free',sorted(P))
for i in sorted(P):
    adj=[j for j,T in H[i].items()if any(C[j]&~T[a]for a in indices(C[i]))]
    print(i,'near',sorted(set(adj)&P),'boundary',sorted(set(adj)-P))
print(w)
