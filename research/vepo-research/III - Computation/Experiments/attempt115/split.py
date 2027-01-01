from functools import cache
@cache
def A(n,d,k):
    if n<=k or d==0:return 0
    if k==1:return n-1
    return min(max(q-1+A(n-q,d-1,k),A(n-q,d,k-1)) for q in range(1,n+1))

@cache
def f(n,d,k):
    if not n:return 0
    if not k:return 10**9
    if not d or n<=k:return 0
    return min(max(q-1+f(n-1,d-1,k),f(n-q,d,k-1)) for q in range(1,n+1))

for n in range(2,42):
    k=2
    feasible=[]
    for q in range(1,n+1):
        waste=max(q-1+f(n-1,n-1,k),f(n-q,n-q,k-1))
        loss=max(q-1+A(n-q,n,k),A(n-q,n,k-1))
        if waste==f(n,n,k) and loss==A(n,n,k):feasible.append(q)
    if not feasible:
        print(n,f(n,n,2),A(n,n,2))
        for q in range(1,n+1):
            print(q,max(q-1+f(n-1,n-1,k),f(n-q,n-q,k-1)),max(q-1+A(n-q,n,k),A(n-q,n,k-1)))
        break
