from functools import cache
@cache
def f(n,d,k):
    if not n:return 0
    if not k:return 10**9
    if not d or n<=k:return 0
    return min(max(q-1+f(n-1,d-1,k),f(n-q,d,k-1)) for q in range(1,n+1))

for n in range(2,31):
    for d in range(1,n+1):
        for k in range(1,n+1):
            u=sum((n-i)//k for i in range(1,d+1))
            if u!=f(n,d,k):
                print('first',n,d,k,u,f(n,d,k))
                break
        else:continue
        break
for k in (2,3,4):print(k,[f(n,n,k) for n in range(1,36)])
