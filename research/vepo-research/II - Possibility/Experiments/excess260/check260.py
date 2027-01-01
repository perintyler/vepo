from boundary259 import *
for i in [14,20]:
    for h in indices(C[i]):
        print(i,V[i][h],[(j,[V[j][k][0]for k in indices(C[j]&~T[h])])for j,T in H[i].items()if C[j]&~T[h]])
for i in [14,20]:
    for b in indices(R[i]):
        print('R',i,b,[(j,list(indices(R[j]&~T[b])))for j,T in A[i].items()if R[j]&~T[b]])
