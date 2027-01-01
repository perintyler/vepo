from math import comb, prod
used=0
def reserve(n):
    global used
    assert used+n<=1500000
    used+=n
def possible(n,k):
    answer=[]
    for t in range(1,k+1):
        reserve(2*n+3)
        r=k-t
        d=t if t%2 else t-1
        # Conditional polynomial is strictly negative at r and has
        # nonnegative values on negative-support supersets.
        def P(j):return prod(j-k-i for i in range(1,d+1))
        assert P(r)<0 and all(P(j)>=0 for j in range(k+1,n+1))
        if n-r<k+d+1:continue
        # Upper and lower positive extremes span an all-positive subcube.
        if (k+d+1)-r>=n-k:continue
        # Force a nonzero outer tail by the moments within this cone.
        # Count maximum possible changes across ranks by dynamic programming.
        dp={0:0}
        for j in range(n+1):
            signs=[]
            if r<=j<=n-r:signs.append(1)
            if not n-k<=j<=k:signs.append(-1)
            old=dp.copy()
            for v in signs:
                dp[v]=max([old.get(v,0)]+[s+int(z*v<0) for z,s in old.items()])
        if max(dp.values())>=k+1:answer.append(t)
    return answer
for n in range(3,101):
    k=(n+1)//2
    a=possible(n,k)
    assert a==([(k-1)//2] if n%8==2 else [])
    assert not possible(n,k+1)
    if a:print("remaining",n,a)
print("units",used)

