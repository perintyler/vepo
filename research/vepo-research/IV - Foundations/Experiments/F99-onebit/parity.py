from itertools import combinations,product
exec(open("verify.py").read().split("used=0")[0])
used=0
for m in (6,8):
    profiles={}
    for length in (2,3):
        for k in range(4):
            for r in range(min(length,k)+1):
                special=set(range(length))
                T=set(range(r))|set(range(length,length+k-r))
                counts={}
                for subset in combinations(range(m),m//2):
                    assert used<35000
                    used+=1
                    key=(len(T.intersection(subset)),len(special.intersection(subset))%2)
                    counts[key]=counts.get(key,0)+1
                profiles[length,k,r]=counts
    for side in (0,1):
        worst=0
        for a in range(4):
            b=3-a
            j0=a if side else b
            base=sum(2*hyp(2*m,m,m,j)*one(m,j,j0,3-j0) for j in range(m//2+1,m+1))
            for r,s in product(range(a+1),range(min(b,2)+1)):
                count=0
                for key in product(profiles[3,a,r],profiles[2,b,s]):
                    assert used<35000
                    used+=1
                    (h,x),(j,y)=key
                    if h+j==1 and x^y==side:
                        count+=profiles[3,a,r][h,x]*profiles[2,b,s][j,y]
                risk=base+F(2*count,C(2*m,m))
                worst=max(worst,risk)
        print(m,side,worst,F(m,2*m-1),worst<=F(m,2*m-1))
print('charged',used)
