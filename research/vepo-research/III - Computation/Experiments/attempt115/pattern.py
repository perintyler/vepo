from functools import cache
@cache
def A(n,d,k):
    if n<=k or d==0:return 0
    if k==1:return n-1
    return min(max(q-1+A(n-q,d-1,k),A(n-q,d,k-1)) for q in range(1,n+1))

for k in range(2,6):
    for d in range(1,6):
        print(k,d,[A(k+i,d,k) for i in range(20)])
for d in [1,2,3,4,8,20]:
    for k in [2,3,4,5]:
        print('capacities d,k',d,k, [next(n for n in range(200) if n-A(n,d,k)>=k+j) - k-j for j in range(12)])
