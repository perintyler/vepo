from math import comb
units=0
for a,b,c in [(1,1,1),(5,2,2),(4,3,1)]:
    Z=a+b+c
    # exact unnormalized masses for depth first and breadth first
    prev=[1]
    for n in range(1,65):
        charge=(2*n+1)*(n+1)+3*n+1
        assert units+charge<=750000
        units+=charge
        pmf=[comb(n,j)*a**(n-j)*(b+c)**j for j in range(n+1)]
        peak=max(pmf)
        A=[a**n,(a+b)*a**(n-1)]
        for q in range(2,2*n+1):
            A.append(a*prev[min(q-1,len(prev)-1)]+(b+c)*prev[q-2])
        prev=A
        F=0
        gap=diff=0
        for q in range(2*n+1):
            if q>=n:F+=pmf[q-n]
            if q<=n:
                B=(a+b)**q*a**(n-q)
            else:
                B=0
                for j in range(n+1):
                    k=min(j,q-n)
                    B+=comb(n,j)*a**(n-j)*(b+c)**k*b**(j-k)
            u,v=min((b,a),(c,b),key=lambda p:p[0]/p[1])
            gap=max(gap,max(A[q],B)-F)
            diff=max(diff,abs(A[q]-B))
            assert min(A[q],B)>=F and gap*u*u<=peak*(2*u*v+v*v)
            if a==b==c:
                assert A[q]==B
                assert A[q]-F==sum(pmf[j]//2**(j+n-q) for j in range(max(0,q-n+1),n+1)) if q>=n else True
        assert F==Z**n
        if n in (4,16,64):print((a,b,c),n,'gap/peak',round(gap/peak,5),'difference/peak',round(diff/peak,5))
print('units with replay',2*units)
